#!/usr/bin/env python3
"""Regrava um pacote do 360 em LZX, com o mesmo conteudo. Se couber, o arquivo sai com o MESMO tamanho
do original (completado com zeros), sem precisar alterar o Xbox360TOC.txt.
Uso: python recomprimir.py original.xxx saida.xxx"""
import os, struct, sys
import inventario_upk as inv
from lzx_compactar import compactar

def recomprimir(entrada):
    d = open(entrada, 'rb').read()
    b = inv.ler(entrada)['dados']
    u = lambda o, f: struct.unpack_from('>' + f, d, o)
    first = d.find(d[:4], 4)
    for o in range(40, first):
        flag, n = u(o, 'II')
        if flag == 4 and 0 < n < 200 and u(o + 16, 'i')[0] == first:
            break
    else:
        raise ValueError('pacote nao esta comprimido em LZX')
    arq = bytearray(d[:first])
    for i in range(n):
        uo, us, co, _ = u(o + 8 + 16 * i, '4i')
        tam_bloco = u(co, '4i')[1]
        blocos = [compactar(b[uo + k:uo + min(k + tam_bloco, us)]) for k in range(0, us, tam_bloco)]
        tabela = b''.join(struct.pack('>2i', len(x), min(tam_bloco, us - k * tam_bloco)) for k, x in enumerate(blocos))
        pos = len(arq)
        arq += d[co:co + 4] + struct.pack('>3i', tam_bloco, sum(map(len, blocos)), us) + tabela + b''.join(blocos)
        struct.pack_into('>4i', arq, o + 8 + 16 * i, uo, us, pos, len(arq) - pos)
    tam = len(arq)
    alvo = len(d) if tam <= len(d) else (tam + 32767) // 32768 * 32768
    return bytes(arq) + bytes(alvo - tam), b

if __name__ == '__main__':
    entrada, saida = sys.argv[1:3]
    assert entrada != saida
    novo, original = recomprimir(entrada)
    print('original', os.path.getsize(entrada), 'novo', len(novo))
    open(saida, 'wb').write(novo)
    ini = struct.unpack_from('>i', original, 16 + struct.unpack_from('>i', original, 12)[0] + 8)[0]  # NameOffset
    assert inv.ler(saida)['dados'][ini:] == original[ini:], 'conteudo diferente'
    print(saida, len(novo), 'bytes; conteudo identico ao original')
