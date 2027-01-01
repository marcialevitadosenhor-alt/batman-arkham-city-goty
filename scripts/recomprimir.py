#!/usr/bin/env python3
"""Regrava um pacote do 360 MANTENDO o formato comprimido LZX, com o mesmo conteudo.
Usa blocos LZX 'sem compactacao' (validos no formato, mas nao reduzem o tamanho).
Uso: python recomprimir.py original.xxx saida.xxx"""
import struct, sys
import inventario_upk as inv
import lzx

def lzx_bruto(dados):
    n = len(dados)
    # bits: E8=0 (1), tipo=3 (3), tamanho (24), alinhamento (4); palavras de 16 bits little-endian
    bits = (3 << 28) | (n << 4)
    fluxo = struct.pack('<HH', bits >> 16, bits & 0xFFFF) + struct.pack('<3I', 1, 1, 1) + dados + b'\0' * (n & 1)
    saida, p, resta, extra = bytearray(), 0, n, 16
    while resta:
        u = min(resta, 32768)
        c = u + extra + (n & 1 if u == resta else 0)
        saida += (struct.pack('>H', c) if u == 32768 else b'\xff' + struct.pack('>HH', u, c)) + fluxo[p:p + c]
        p, resta, extra = p + c, resta - u, 0
    return bytes(saida) + bytes(5)  # zeros finais, como nos blocos originais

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
        blocos = [lzx_bruto(b[uo + k:uo + min(k + tam_bloco, us)]) for k in range(0, us, tam_bloco)]
        tabela = b''.join(struct.pack('>2i', len(x), min(tam_bloco, us - k * tam_bloco)) for k, x in enumerate(blocos))
        pos = len(arq)
        arq += d[co:co + 4] + struct.pack('>3i', tam_bloco, sum(map(len, blocos)), us) + tabela + b''.join(blocos)
        struct.pack_into('>4i', arq, o + 8 + 16 * i, uo, us, pos, len(arq) - pos)
    return bytes(arq), b

if __name__ == '__main__':
    entrada, saida = sys.argv[1:3]
    assert entrada != saida
    novo, original = recomprimir(entrada)
    open(saida, 'wb').write(novo)
    ini = struct.unpack_from('>i', original, 16 + struct.unpack_from('>i', original, 12)[0] + 8)[0]  # NameOffset
    assert inv.ler(saida)['dados'][ini:] == original[ini:], 'conteudo diferente'
    print(saida, len(novo), 'bytes; conteudo identico ao original')
