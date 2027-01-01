#!/usr/bin/env python3
"""Fumaça verde do Coringa com peças que já existem em Playable_Batman_SF (Xbox 360). Experimental.

Aplica-se sobre a saída (sem compressão) de converter_movimentos.py:
- pinta de verde a fumaça fx_muzzle_Smokeonly_p (usada pelo jogo no disparo de arpão);
- reaproveita um RAnimNotify_SpawnParticleFX (mão direita) para disparar essa fumaça;
- acrescenta o evento ao atordoamento com a capa e às finalizações pela frente.
Uso: python fumaca_verde.py original.xxx convertido_sem_compressao.xxx saida.xxx"""
import struct, sys
import converter_movimentos as cm
import inventario_upk as inv
import reduzir_animacao

VERDE = (0.10, 0.90, 0.10)
# sequência -> momento do evento, como fração da duração
ALVOS = {('BM_Attack', 'CapeDistract_Close_Forward'): 0.30, ('BM_Attack', 'CapeDistract_Far_Forward'): 0.30,
         ('BM_PredAttack', 'Silent_Takedown_Front_01'): None, ('BM_PredAttack', 'Silent_Takedown_Front_02'): None,
         ('BM_PredAttack', 'Silent_Takedown_Front_01_Quick'): None,
         ('BM_PredAttack', 'Silent_Takedown_Front_02_Quick'): None}
FRACAO_SPRAY = 0.12  # no mod: 0,7 s de 5,83 s na Silent_Takedown_Front_01


def eventos(cru):
    """Separa a propriedade Notifies em [(tempo, bytes do elemento)]."""
    n = struct.unpack_from('>i', cru, 20)[0]
    p, saida = 24, []
    for _ in range(n):
        ini, tempo = p, 0.0
        while struct.unpack_from('>H', cru, p)[0]:
            tipo, pos = struct.unpack_from('>2H', cru, p)
            if tipo == 4 and pos == 0:
                tempo = struct.unpack_from('>f', cru, p + 4)[0]
            p += 4 + cm.SIMPLES[tipo]
        p += 2
        saida.append((tempo, cru[ini:p]))
    assert p == len(cru), 'lista de eventos fora do padrão'
    return saida


def aplicar(original, convertido, saida, fracao_spray=FRACAO_SPRAY):
    ro, r = inv.ler(original), inv.ler(convertido)
    arq = bytearray(open(convertido, 'rb').read())
    assert bytes(r['dados']) == bytes(arq), 'a entrada precisa estar sem compressão'
    N, ex = r['nomes'], cm.exportacoes(r)
    espaco = {x['entrada']: x['tamanho'] for x in cm.exportacoes(ro)}
    indice = lambda classe, nome: next(i + 1 for i, x in enumerate(ex) if x['classe'] == classe and x['nome'] == nome)
    fumaca = indice('ParticleSystem', 'fx_muzzle_Smokeonly_p')

    # 1. cor (e transparência) da fumaça
    def pertence(k):
        while k:
            if k == fumaca:
                return True
            k = ex[k - 1]['dono']
        return False

    def tabela(x, nome_estrutura):
        d = x['dados']
        props, _ = cm.propriedades(d, '>', N)
        for _, _, nome, cru in props:
            if nome == nome_estrutura:
                sub, _ = cm.propriedades(cru[16:], '>', N)  # cru[20:] são as propriedades internas
                for _, _, n2, c2 in sub:
                    if n2 == 'LookupTable':
                        ini = x['offset'] + d.index(cru) + cru.index(c2) + 24
                        return ini, struct.unpack_from('>i', c2, 20)[0]
        return None

    pintados = 0
    for i, x in enumerate(ex):
        if x['classe'] != 'ParticleModuleColorOverLife' or not pertence(i + 1):
            continue
        t = tabela(x, 'ColorOverLife')
        if t:
            ini, q = t
            assert (q - 2) % 3 == 0
            struct.pack_into('>2f', arq, ini, min(VERDE), max(VERDE))
            for k in range(2, q, 3):
                struct.pack_into('>3f', arq, ini + 4 * k, *VERDE)
            pintados += 1
        t = tabela(x, 'AlphaOverLife')
        if t:
            ini, q = t
            valores = [min(1.0, v * 5) for v in struct.unpack_from('>%df' % q, arq, ini)]
            struct.pack_into('>%df' % q, arq, ini, *valores)
    assert pintados

    # 2. o evento de "FloorKO_Attack_Front" passa a ser a fumaça; aquela finalização usa o evento igual
    #    de "FloorKO_Attack", para não mudar
    _, pred, _, _ = cm.conjunto(r, 'BM_PredAttack')
    numero = {x['entrada']: i + 1 for i, x in enumerate(ex)}
    def evento_de(seq):
        dono = numero[pred[seq]['entrada']]
        return next(i + 1 for i, x in enumerate(ex) if x['classe'] == 'RAnimNotify_SpawnParticleFX' and x['dono'] == dono)
    gas, soco = evento_de('FloorKO_Attack_Front'), evento_de('FloorKO_Attack')
    face = indice('ParticleSystem', 'fx_facePunchonFloor_p')
    x = ex[gas - 1]
    assert x['dados'].count(struct.pack('>i', face)) == 1
    p = x['offset'] + x['dados'].index(struct.pack('>i', face))
    struct.pack_into('>i', arq, p, fumaca)
    s = pred['FloorKO_Attack_Front']
    d = s['dados']
    assert d.count(struct.pack('>HHi', 0x10, 4, gas)) == 1
    p = s['offset'] + d.index(struct.pack('>HHi', 0x10, 4, gas))
    struct.pack_into('>i', arq, p + 4, soco)

    # 3. novo evento nas sequências escolhidas
    feitas = []
    for (conj, nome), fracao in ALVOS.items():
        alvo = cm.conjunto(r, conj)[1][nome]
        props, bloco = cm.partes(alvo['dados'], '>', N)
        duracao = struct.unpack('>f', next(t[3] for t in props if t[:2] == (4, 64))[4:])[0]
        tempo = duracao * (fracao_spray if fracao is None else fracao)
        novo = struct.pack('>HHf', 4, 0, tempo) + struct.pack('>HHi', 0x10, 4, gas) + bytes(2)
        cru = next(t[3] for t in props if t[2] == 'Notifies')
        lista = sorted(eventos(cru) + [(tempo, novo)], key=lambda e: e[0])
        corpo = struct.pack('>i', len(lista)) + b''.join(e[1] for e in lista)
        nova = cru[:12] + struct.pack('>2i', len(corpo), 0) + corpo
        cab = alvo['dados'][:4] + b''.join(nova if t[2] == 'Notifies' else t[3] for t in props) + bytes(10)
        maximo = espaco[alvo['entrada']] - len(cab) - 4
        if len(bloco) > maximo:
            bloco, _ = reduzir_animacao.ajustar(bloco, maximo)
        dados = cab + struct.pack('>i', len(bloco)) + bloco
        struct.pack_into('>i', arq, alvo['entrada'] + 36, len(dados))
        arq[alvo['offset']:alvo['offset'] + espaco[alvo['entrada']]] = dados + bytes(espaco[alvo['entrada']] - len(dados))
        feitas.append((nome, round(tempo, 2)))
    assert len(arq) == len(ro['dados'])
    open(saida, 'wb').write(arq)
    return feitas, pintados


if __name__ == '__main__':
    original, convertido, saida = sys.argv[1:4]
    assert saida not in (original, convertido)
    print(aplicar(original, convertido, saida, *map(float, sys.argv[4:5])))
