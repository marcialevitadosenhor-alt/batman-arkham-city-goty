#!/usr/bin/env python3
"""Comprime em LZX um pacote montado sem compressao (ex.: trocar_malha.py), usando o cabecalho do pacote
base do qual ele saiu. Completa o arquivo ate um multiplo de 32 KB.
Uso: python comprimir_pacote.py base_original.xxx montado.xxx saida.xxx"""
import struct, sys
import inventario_upk as inv
from lzx_compactar import compactar

def blocos_originais(d, o, n):
    """Blocos comprimidos do pacote base: (posição, tamanho) descomprimidos -> bytes comprimidos."""
    mapa = {}
    for i in range(n):
        uo, us, co, _ = struct.unpack_from('>4i', d, o + 8 + 16 * i)
        bs = struct.unpack_from('>i', d, co + 4)[0]
        nb = (us + bs - 1) // bs
        p = co + 16 + 8 * nb
        for k in range(nb):
            cs, size = struct.unpack_from('>2i', d, co + 16 + 8 * k)
            mapa[uo + k * bs, size] = d[p:p + cs]
            p += cs
    return mapa

def comprimir(base, montado, forcar=()):
    d, m = open(base, 'rb').read(), open(montado, 'rb').read()
    u = lambda o, f: struct.unpack_from('>' + f, d, o)
    first = d.find(d[:4], 4)
    for o in range(40, first):
        flag, n = u(o, 'II')
        if flag == 4 and 0 < n < 200 and u(o + 16, 'i')[0] == first:
            break
    faixas = [list(u(o + 8 + 16 * i, '2i')) for i in range(n)]  # (posicao, tamanho) descomprimidos
    inicio = faixas[0][0]
    resto = len(m) - sum(faixas[-1])
    if faixas[-1][1] + resto <= 0x100000:
        faixas[-1][1] += resto
    else:
        faixas.append([sum(faixas[-1]), resto])
    # cabecalho: o do arquivo montado, com a tabela de blocos de volta e o indicador de compressao
    cab = bytearray(m[:o]) + struct.pack('>II', 4, len(faixas)) + bytes(16 * len(faixas)) + m[o + 8:inicio]
    p = 16 + struct.unpack_from('>i', m, 12)[0]
    struct.pack_into('>I', cab, p, struct.unpack_from('>I', cab, p)[0] | 0x02000000)
    arq = cab
    antigos, original = blocos_originais(d, o, n), inv.ler(base)['dados']

    def bloco(ini, fim):
        # conteúdo igual ao do original: reaproveita os bytes comprimidos do próprio jogo
        velho = antigos.get((ini, fim - ini))
        if velho is not None and original[ini:fim] == m[ini:fim] and ini not in forcar:
            return velho
        return compactar(m[ini:fim])

    for i, (uo, us) in enumerate(faixas):
        blocos = [bloco(uo + k, uo + min(k + 131072, us)) for k in range(0, us, 131072)]
        tabela = b''.join(struct.pack('>2i', len(x), min(131072, us - k * 131072)) for k, x in enumerate(blocos))
        pos = len(arq)
        arq += d[:4] + struct.pack('>3i', 131072, sum(map(len, blocos)), us) + tabela + b''.join(blocos)
        struct.pack_into('>4i', arq, o + 8 + 16 * i, uo, us, pos, len(arq) - pos)
    # nunca menor que o original: o Xbox360TOC.txt continua valendo
    total = max(len(arq) + (-len(arq) % 32768), len(d))
    return bytes(arq) + bytes(total - len(arq)), m, inicio

if __name__ == '__main__':
    base, montado, saida = sys.argv[1:4]
    assert saida not in (base, montado)
    novo, m, inicio = comprimir(base, montado)
    open(saida, 'wb').write(novo)
    assert inv.ler(saida)['dados'][inicio:] == m[inicio:], 'conteudo diferente'
    print(saida, len(novo), 'bytes; conteudo conferido')
