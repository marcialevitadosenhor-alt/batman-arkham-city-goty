#!/usr/bin/env python3
"""Spray do Coringa com os valores do mod, em efeitos que já existem em Playable_Batman_SF (360). Experimental.

Aplica-se sobre a saída (sem compressão) de converter_movimentos.py:
- fx_muzzle_Smokeonly_p recebe os valores de "Spray_can" (finalização pela frente);
- fx_GrabFloorSmoke_p recebe os valores de "fx_JokerSpray_p" (atordoamento com a capa);
- dois RAnimNotify_SpawnParticleFX que já existem são reaproveitados para dispará-los.
Os materiais são os do 360 (os do mod são compilados para PC).
Uso: python fumaca_verde.py mod.upk original.xxx convertido_sem_compressao.xxx saida.xxx"""
import struct, sys
import converter_movimentos as cm
import inventario_upk as inv
import reduzir_animacao

SIMPLES = {2: 4, 4: 4, 6: 8, 11: 12, 12: 12, 16: 4}
CAPA = ('CapeDistract_Close_Forward', 'CapeDistract_Far_Forward')
FRENTE = tuple('Silent_Takedown_Front_0%d%s' % (n, q) for n in (1, 2) for q in ('', '_Quick'))
FRACAO_CAPA = 0.30   # momento do golpe no mod (0,65 a 0,74 s de 2,5 s)
FRACAO_FRENTE = 0.12  # no mod: 0,7 s de 5,83 s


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



def distribuicoes(d, e, nomes):
    """Tabelas de um módulo: nome -> posições (dentro do objeto) da tabela, escala e início do tempo."""
    saida = {}

    def andar(p, estrutura):
        while True:
            tipo = struct.unpack_from(e + 'H', d, p)[0]
            if tipo == 0:
                return
            pos = struct.unpack_from(e + 'H', d, p + 2)[0]
            if tipo in SIMPLES:
                if tipo == 4 and estrutura:
                    # escala e início do tempo ficam nas posições 16/20 (PC) e 12/16 ou 16/20 (360)
                    saida.setdefault(estrutura, {}).setdefault('floats', []).append((pos, p + 4))
                p += 4 + SIMPLES[tipo]
                continue
            n, _, tam, _ = struct.unpack_from(e + '4i', d, p + 4)
            q = p + 20
            if tipo == 3:
                p = q + 1
                continue
            if tipo == 10:
                andar(q, nomes[n])
            elif nomes[n] == 'LookupTable':
                saida.setdefault(estrutura, {})['tabela'] = (q + 4, struct.unpack_from(e + 'i', d, q)[0])
            p = q + tam

    andar(4, None)
    return saida


def emissor(r, ex, sistema):
    """Índices (1..n) dos módulos do primeiro emissor de um sistema, na ordem em que aparecem."""
    alvo = next(i for i, x in enumerate(ex) if x['classe'] == 'ParticleSystem' and x['nome'] == sistema) + 1
    emis = next(i for i, x in enumerate(ex) if x['classe'] == 'ParticleSpriteEmitter' and x['dono'] == alvo) + 1
    lod = next(i for i, x in enumerate(ex) if x['dono'] == emis) + 1
    d, refs = ex[lod - 1]['dados'], []
    for k in range(len(d) - 3):
        v = struct.unpack_from(r['ordem'] + 'i', d, k)[0]
        if 0 < v <= len(ex) and ex[v - 1]['classe'].startswith('ParticleModule') and v not in refs:
            refs.append(v)
    return alvo, lod, refs


def curva(r, x, nome):
    """Lê uma distribuição: (entradas, escala, início). Cada entrada tem 1 ou 3 valores."""
    e = r['ordem']
    info = distribuicoes(x['dados'], e, r['nomes'])[nome]
    ini, q = info['tabela']
    v = struct.unpack_from(e + '%df' % q, x['dados'], ini)
    fl = [struct.unpack_from(e + 'f', x['dados'], p)[0] for _, p in sorted(info.get('floats', []))]
    return list(v[2:]), (fl + [0.0, 0.0])[:2]


def aplicar(mod, original, convertido, saida):
    rm, ro, r = inv.ler(mod), inv.ler(original), inv.ler(convertido)
    arq = bytearray(open(convertido, 'rb').read())
    assert bytes(r['dados']) == bytes(arq), 'a entrada precisa estar sem compressão'
    N, ex, exm = r['nomes'], cm.exportacoes(r), cm.exportacoes(rm)
    espaco = {x['entrada']: x['tamanho'] for x in cm.exportacoes(ro)}
    indice = lambda classe, nome: next(i + 1 for i, x in enumerate(ex) if x['classe'] == classe and x['nome'] == nome)

    def modulos(rr, lista, refs, classe):
        return [i for i in refs if lista[i - 1]['classe'] == 'ParticleModule' + classe]

    def gravar(k, nome, entradas, passo, tempo=None):
        """Escreve a curva no módulo k do 360, reamostrando se a tabela tiver outro tamanho."""
        x = ex[k - 1]
        info = distribuicoes(x['dados'], '>', N)[nome]
        ini, q = info['tabela']
        n, m = (q - 2) // passo, len(entradas) // passo
        assert (q - 2) % passo == 0 and n >= 1
        linhas = [entradas[i * passo:(i + 1) * passo] for i in range(m)]
        fl = sorted(info.get('floats', []))
        if n == m:
            novas = linhas
            if tempo and len(fl) == 2:
                for (_, p), v in zip(fl, tempo):
                    struct.pack_into('>f', arq, x['offset'] + p, v)
        else:
            escala, comeco = tempo if tempo else (m - 1, 0.0)
            novas = []
            for i in range(n):
                t = i / (n - 1) if n > 1 else 0.0
                u = min(max((t - comeco) * escala, 0.0), m - 1.0)
                a = int(u)
                b = min(a + 1, m - 1)
                novas.append([linhas[a][c] + (linhas[b][c] - linhas[a][c]) * (u - a) for c in range(passo)])
            if len(fl) == 2:
                struct.pack_into('>f', arq, x['offset'] + fl[0][1], float(n - 1))
                struct.pack_into('>f', arq, x['offset'] + fl[1][1], 0.0)
        planos = [v for linha in novas for v in linha]
        struct.pack_into('>%df' % q, arq, x['offset'] + ini, min(planos), max(planos), *planos)

    def copiar(destino, classe, fonte_sistema, nome, passo, inverter_x=False, ordem=0):
        _, _, refs_m = emissor(rm, exm, fonte_sistema)
        fonte = modulos(rm, exm, refs_m, classe)[ordem]
        entradas, tempo = curva(rm, exm[fonte - 1], nome)
        if inverter_x:
            entradas = [-v if i % 3 == 0 else v for i, v in enumerate(entradas)]
        gravar(destino, nome, entradas, passo, tempo if any(tempo) else None)

    # 1. valores do mod nos dois efeitos do 360
    sistemas = {}
    for destino, fonte in (('fx_muzzle_Smokeonly_p', 'Spray_can'), ('fx_GrabFloorSmoke_p', 'fx_JokerSpray_p')):
        sistema, lod, refs = emissor(r, ex, destino)
        sistemas[fonte] = sistema
        alvo = lambda classe, refs=refs: modulos(r, ex, refs, classe)[0]
        copiar(alvo('Lifetime'), 'Lifetime', fonte, 'Lifetime', 1)
        copiar(alvo('Size'), 'Size', fonte, 'StartSize', 3)
        copiar(alvo('Velocity'), 'Velocity', fonte, 'StartVelocity', 3, inverter_x=fonte == 'fx_JokerSpray_p')
        copiar(alvo('ColorOverLife'), 'ColorOverLife', fonte, 'ColorOverLife', 3)
        copiar(alvo('ColorOverLife'), 'ColorOverLife', fonte, 'AlphaOverLife', 1)
        tamanho_vida = alvo('SizeMultiplyLife')
        if fonte == 'Spray_can':
            # troca por módulos vizinhos cujas tabelas comportam os valores do mod
            outros = emissor_n(r, ex, sistema, 1)
            for classe in ('SizeMultiplyLife', 'Spawn'):
                velho, novo = alvo(classe), modulos(r, ex, outros, classe)[0]
                x = ex[lod - 1]
                for k in range(len(x['dados']) - 3):
                    if struct.unpack_from('>i', x['dados'], k)[0] == velho:
                        struct.pack_into('>i', arq, x['offset'] + k, novo)
                if classe == 'SizeMultiplyLife':
                    tamanho_vida = novo
                else:
                    copiar(novo, 'Spawn', fonte, 'Rate', 1)
            copiar(alvo('Acceleration'), 'Acceleration', fonte, 'Acceleration', 3)
            copiar(alvo('VelocityOverLifetime'), 'VelocityOverLifetime', fonte, 'VelOverLife', 3)
            # os outros emissores da fumaça do arpão ficam invisíveis
            for n in (1, 2):
                for k in modulos(r, ex, emissor_n(r, ex, sistema, n), 'Size'):
                    gravar(k, 'StartSize', [0.0] * 3, 3)
        copiar(tamanho_vida, 'SizeMultiplyLife', fonte, 'LifeMultiplier', 3)

    # 2. dois eventos reaproveitados
    numero = {x['entrada']: i + 1 for i, x in enumerate(ex)}

    def sequencia(conj, nome):
        return cm.conjunto(r, conj)[1][nome]

    def evento_de(conj, nome):
        dono = numero[sequencia(conj, nome)['entrada']]
        return next(i + 1 for i, x in enumerate(ex) if x['classe'] == 'RAnimNotify_SpawnParticleFX' and x['dono'] == dono)

    def trocar(x, velho, novo):
        padrao = struct.pack('>HH', 0x10, 4) + struct.pack('>i', velho)
        assert x['dados'].count(padrao) == 1
        struct.pack_into('>i', arq, x['offset'] + x['dados'].index(padrao) + 4, novo)

    def apontar(evento, sistema, curto):
        x = ex[evento - 1]
        dados = x['dados'][:4] + struct.pack('>HHi', 0x10, 0x3c, sistema) + bytes(2)
        assert len(dados) <= x['tamanho']
        struct.pack_into('>i', arq, x['entrada'] + 36, len(dados))
        arq[x['offset']:x['offset'] + x['tamanho']] = dados + bytes(x['tamanho'] - len(dados))

    gas_frente = evento_de('BM_PredAttack', 'FloorKO_Attack_Front')
    trocar(sequencia('BM_PredAttack', 'FloorKO_Attack_Front'), gas_frente, evento_de('BM_PredAttack', 'FloorKO_Attack'))
    gas_capa = evento_de('BM_TG_Takedown', 'Floor_Takedown_Close')
    trocar(sequencia('BM_TG_Takedown', 'Floor_Takedown_Close'), gas_capa, evento_de('BM_TG_Takedown', 'Floor_Takedown_Far'))
    apontar(gas_frente, sistemas['Spray_can'], True)
    apontar(gas_capa, sistemas['fx_JokerSpray_p'], True)

    # 3. novo evento nas sequências escolhidas
    feitas = []
    alvos = [('BM_Attack', n, FRACAO_CAPA, gas_capa) for n in CAPA] + \
            [('BM_PredAttack', n, FRACAO_FRENTE, gas_frente) for n in FRENTE]
    for conj, nome, fracao, gas in alvos:
        alvo = sequencia(conj, nome)
        props, bloco = cm.partes(alvo['dados'], '>', N)
        duracao = struct.unpack('>f', next(t[3] for t in props if t[:2] == (4, 64))[4:])[0]
        tempo = duracao * fracao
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
    return feitas


def emissor_n(r, ex, sistema, n):
    """Módulos do n-ésimo emissor (0, 1, 2...) de um sistema."""
    emis = [i + 1 for i, x in enumerate(ex) if x['classe'] == 'ParticleSpriteEmitter' and x['dono'] == sistema][n]
    lod = next(x for x in ex if x['dono'] == emis)
    d, refs = lod['dados'], []
    for k in range(len(d) - 3):
        v = struct.unpack_from(r['ordem'] + 'i', d, k)[0]
        if 0 < v <= len(ex) and ex[v - 1]['classe'].startswith('ParticleModule') and v not in refs:
            refs.append(v)
    return refs


if __name__ == '__main__':
    mod, original, convertido, saida = sys.argv[1:5]
    assert saida not in (mod, original, convertido)
    print(aplicar(mod, original, convertido, saida))
