#!/usr/bin/env python3
"""Coloca os movimentos do Coringa (JK_Movement, mod de PC) no lugar dos movimentos de mesmo nome do
Batman (BM_Movement) em Playable_Batman_SF.xxx do Xbox 360. Experimental.

Troca só os dados de movimento e os valores numéricos; eventos (sons, passos) e opções de colisão
continuam os do Batman. A lista de ossos, a tabela de nomes e o tamanho do pacote não mudam.

Uso: python converter_movimentos.py Playable_Joker_SF.upk Playable_Batman_SF.xxx saida_sem_compressao.xxx
Depois: python comprimir_pacote.py Playable_Batman_SF.xxx saida_sem_compressao.xxx saida_final.xxx"""
import re, struct, sys
import animzip
import reduzir_animacao
import inventario_upk as inv
from regravar import regravar

# posição de cada propriedade na classe AnimSequence: PC -> Xbox 360 (conferido nos pares idênticos)
POSICAO = {44: 40, 52: 48, 64: 60, 68: 64, 72: 68, 76: 72, 122: 102, 172: 128, 184: 140, 188: 144,
           228: 184, 232: 188, 248: 204, 252: 208, 256: 212, 260: 216, 264: 220, 268: 224, 272: 228,
           276: 232, 280: 236, 284: 240, 292: 248, 296: 252, 300: 256, 320: 272, 332: 284}
SIMPLES = {2: 4, 4: 4, 6: 8, 11: 12, 12: 12, 16: 4}
NUMERICOS = (2, 4, 11, 12)


def propriedades(d, e, nomes):
    """Lê as propriedades compactas. Devolve [(tipo, posição, nome, bytes completos)] e o fim."""
    p, lista = 4, []
    while True:
        tipo = struct.unpack_from(e + 'H', d, p)[0]
        if tipo == 0:
            return lista, p + 2
        pos = struct.unpack_from(e + 'H', d, p + 2)[0]
        nome = None
        if tipo in SIMPLES:
            fim = p + 4 + SIMPLES[tipo]
        else:
            n, _, tam, _ = struct.unpack_from(e + '4i', d, p + 4)
            nome = nomes[n]
            fim = p + 20 + (1 if tipo == 3 else tam)
        lista.append((tipo, pos, nome, d[p:fim]))
        p = fim


def partes(d, e, nomes):
    props, p = propriedades(d, e, nomes)
    assert d[p:p + 8] == bytes(8), 'animação com dados fora do padrão'
    assert struct.unpack_from(e + 'i', d, p + 8)[0] == len(d) - p - 12
    return props, d[p + 12:]


def remapear_ossos(bloco, mapa):
    """Troca os índices de osso (1 byte cada) de todas as faixas de um bloco já em big-endian."""
    s = bytearray(bloco)
    ur, ut, nr, o_r, nt, o_t = struct.unpack_from('>6i', bloco, 0)
    faixas = [p for p in (ur, ut) if p >= 0] + [o_r + 12 * i for i in range(nr)] + [o_t + 12 * i for i in range(nt)]
    feitos = set()
    for p in faixas:
        _, ossos, _, info, _ = struct.unpack_from('>BBHii', bloco, p)
        for k in range(info, info + ossos):
            if k not in feitos:
                assert bloco[k] in mapa, 'a animação usa um osso que o Batman não tem'
                s[k] = mapa[bloco[k]]
                feitos.add(k)
    return bytes(s)


def juntar(origem, nomes_o, destino, nomes_d, indice_nome, mapa):
    """Monta a animação nova: movimento e números da origem (PC), eventos e opções do destino (360)."""
    po, bloco = partes(origem, '<', nomes_o)
    pd, _ = partes(destino, '>', nomes_d)
    novas = [t for t in pd if t[0] not in NUMERICOS + (3,)]
    for tipo, pos, nome, cru in po:
        cab = struct.pack('>HH', tipo, POSICAO.get(pos, -1) % 65536)
        if tipo in NUMERICOS:
            v = cru[4:]
            novas.append((tipo, POSICAO[pos], None, cab + b''.join(v[i:i + 4][::-1] for i in range(0, len(v), 4))))
        elif tipo == 3:
            _, num, tam, vetor = struct.unpack_from('<4i', cru, 4)
            novas.append((tipo, POSICAO[pos], nome, cab + struct.pack('>4i', indice_nome(nome), num, tam, vetor) + cru[20:]))
    novas.sort(key=lambda t: t[1])
    bloco = remapear_ossos(animzip.converter(bloco, '<'), mapa)
    return (destino[:4] + b''.join(t[3] for t in novas) + bytes(2) + bytes(8)
            + struct.pack('>i', len(bloco)) + bloco)


def exportacoes(r):
    """Posição de cada entrada da tabela de exportação e o objeto que a contém."""
    b, e = r['dados'], r['ordem']
    u = lambda o: struct.unpack_from(e + 'i', b, o)[0]
    p = u(16 + u(12) + 16)
    saida = []
    for x in r['exports']:
        saida.append(dict(x, entrada=p, dono=u(p + 8), dados=b[x['offset']:x['offset'] + x['tamanho']]))
        p += 72 + 4 * u(p + 48)
    return saida


def conjunto(r, nome):
    ex = exportacoes(r)
    i = next(k for k, x in enumerate(ex) if x['classe'] == 'AnimSet' and x['nome'] == nome)
    seqs = {}
    for x in ex:
        if x['classe'] == 'AnimSequence' and x['dono'] == i + 1:
            props, _ = partes(x['dados'], r['ordem'], r['nomes'])
            cru = next(t[3] for t in props if t[0] == 6)
            n, num = struct.unpack_from(r['ordem'] + '2i', cru, 4)
            seqs[r['nomes'][n] + ('_%d' % (num - 1) if num else '')] = x
    props, _ = propriedades(ex[i]['dados'], r['ordem'], r['nomes'])
    lista = next(t[3] for t in props if t[2] == 'TrackBoneNames')
    ossos = []
    for k in range(struct.unpack_from(r['ordem'] + 'i', lista, 20)[0]):
        n, num = struct.unpack_from(r['ordem'] + '2i', lista, 24 + 8 * k)
        ossos.append(r['nomes'][n] + ('_%d' % (num - 1) if num else ''))
    return ex[i], seqs, ossos, lista


def montar(mod, base, saida, origem_nome='JK_Movement', destino_nome='BM_Movement', sem_mover=False, reduzir=False, pares=None, variantes=(), furtivas=False):
    """Grava o pacote sem compressão, sem mudar o cabeçalho, os nomes nem o tamanho: só os objetos entre
    a primeira e a última animação alterada são reacomodados dentro do mesmo espaço."""
    rm, rx = inv.ler(mod), inv.ler(base)
    arq = bytearray(regravar(base)[0])
    novos = {}
    for origem_nome, destino_nome in pares or [(origem_nome, destino_nome)]:
        _, seqs_m, ossos_m, _ = conjunto(rm, origem_nome)
        _, seqs_x, ossos_x, _ = conjunto(rx, destino_nome)
        # ossos que o Batman não tem ficam fora do mapa; nenhuma animação trocada pode usá-los
        mapa = {i: ossos_x.index(o) for i, o in enumerate(ossos_m) if o in ossos_x}
        for n in sorted(seqs_m.keys() & seqs_x.keys()):
            x = seqs_x[n]
            try:
                dados = juntar(seqs_m[n]['dados'], rm['nomes'], x['dados'], rx['nomes'], rx['nomes'].index, mapa)
            except (AssertionError, KeyError) as erro:  # ossos ou propriedades sem equivalente
                print('fora:', origem_nome, n, erro)
                continue
            if dados != x['dados']:
                novos[x['entrada']] = (n, dados)

    # golpes: o jogo alterna entre várias versões (_01, _02...); todas recebem um golpe do mesmo tipo
    for origem_nome, destino_nome in variantes:
        assert sem_mover and reduzir
        _, seqs_m, ossos_m, _ = conjunto(rm, origem_nome)
        _, seqs_x, ossos_x, _ = conjunto(rx, destino_nome)
        mapa = {i: ossos_x.index(o) for i, o in enumerate(ossos_m) if o in ossos_x}
        tipo = lambda n: re.sub(r'_\d+$', '', n)
        usados = {}
        for n in sorted(seqs_x):
            fontes = [f for f in sorted(seqs_m) if tipo(f) == tipo(n)]
            if not fontes:
                continue
            x, k = seqs_x[n], usados.get(tipo(n), 0)
            usados[tipo(n)] = k + 1
            fonte = fontes[k % len(fontes)]
            novos[x['entrada']] = (n, juntar(seqs_m[fonte]['dados'], rm['nomes'], x['dados'],
                                             rx['nomes'], rx['nomes'].index, mapa))

    # finalizações: Batman e inimigo recebem o mesmo par do Coringa em todas as versões
    if furtivas:
        assert sem_mover and reduzir
        for origem_nome, destino_nome in (('JK_PredAttack', 'BM_PredAttack'), ('TG_JK_PredAttack', 'TG_BM_PredAttack')):
            _, seqs_m, ossos_m, _ = conjunto(rm, origem_nome)
            _, seqs_x, ossos_x, _ = conjunto(rx, destino_nome)
            mapa = {i: ossos_x.index(o) for i, o in enumerate(ossos_m) if o in ossos_x}
            for n, x in seqs_x.items():
                v = re.fullmatch(r'Silent_Takedown_(Back|Front)_0(\d)(_Quick)?', n)
                if not v:
                    continue
                numero = (int(v[2]) - 1) % 2 + 1 if v[1] == 'Back' else 1
                fonte = 'Silent_Takedown_%s_0%d' % (v[1], numero)
                novos[x['entrada']] = (n, juntar(seqs_m[fonte]['dados'], rm['nomes'], x['dados'],
                                                 rx['nomes'], rx['nomes'].index, mapa))

    if sem_mover:
        # só as animações que cabem no lugar da original; nenhum objeto muda de posição
        feitas = []
        for x in exportacoes(rx):
            n, dados = novos.get(x['entrada'], (None, None))
            if n and len(dados) > x['tamanho'] and reduzir:
                # menos quadros-chave, até caber no lugar da original
                _, bloco = partes(dados, '>', rx['nomes'])
                cab = dados[:len(dados) - len(bloco) - 4]
                bloco, limite = reduzir_animacao.ajustar(bloco, x['tamanho'] - len(cab) - 4)
                dados = cab + struct.pack('>i', len(bloco)) + bloco
                print('reduzida:', n, 'até', limite, 'quadros-chave')
            if n and len(dados) <= x['tamanho']:
                struct.pack_into('>i', arq, x['entrada'] + 36, len(dados))
                arq[x['offset']:x['offset'] + x['tamanho']] = dados + bytes(x['tamanho'] - len(dados))
                feitas.append(n)
        assert len(arq) == len(rx['dados'])
        open(saida, 'wb').write(arq)
        return sorted(feitas), [], 0

    ex = sorted(exportacoes(rx), key=lambda x: x['offset'])
    alterados = [i for i, x in enumerate(ex) if x['entrada'] in novos]
    faixa = ex[alterados[0]:alterados[-1] + 1]
    inicio, fim = faixa[0]['offset'], faixa[-1]['offset'] + faixa[-1]['tamanho']
    # dados com endereço gravado dentro deles (texturas, sons) não podem mudar de lugar
    assert {x['classe'] for x in faixa} <= {'AnimSequence', 'AnimSet'} or all(
        x['classe'].startswith(('Anim', 'RAnim')) for x in faixa), {x['classe'] for x in faixa}
    regiao = bytearray()
    for x in faixa:
        dados = novos[x['entrada']][1] if x['entrada'] in novos else x['dados']
        struct.pack_into('>2i', arq, x['entrada'] + 36, len(dados), inicio + len(regiao))
        regiao += dados
    assert len(regiao) <= fim - inicio, 'não cabe no espaço original: sobram %d' % (len(regiao) - fim + inicio)
    arq[inicio:fim] = regiao + bytes(fim - inicio - len(regiao))
    assert len(arq) == len(rx['dados'])
    open(saida, 'wb').write(arq)
    return sorted(n for n, _ in novos.values()), faixa, fim - inicio - len(regiao)


if __name__ == '__main__':
    mod, base, saida = sys.argv[1:4]
    sem_mover = '--sem-mover' in sys.argv
    reduzir = '--reduzir' in sys.argv
    # ex.: --conjuntos=JK_Movement:BM_Movement,JK_Attack:BM_Attack
    pares = [tuple(p.split(':')) for a in sys.argv if a.startswith('--conjuntos=')
             for p in a.split('=', 1)[1].split(',')]
    variantes = [tuple(p.split(':')) for a in sys.argv if a.startswith('--variantes=')
                 for p in a.split('=', 1)[1].split(',')]
    assert saida not in (mod, base)
    feitas, faixa, folga = montar(mod, base, saida, sem_mover=sem_mover, reduzir=reduzir, pares=pares, variantes=variantes,
                                   furtivas='--furtivas' in sys.argv)
    print(len(feitas), 'movimentos trocados;', len(faixa), 'objetos na faixa; sobra', folga, 'bytes')
    print(' '.join(feitas))
