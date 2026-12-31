#!/usr/bin/env python3
"""Converte um mip DXT1/DXT5 entre a ordem linear (PC) e a do Xbox 360 (blocos 'tiled' + troca de bytes).
Prova de conceito: nao trata mips menores que 128x128 nem o empacotamento da cauda de mips."""
import struct

def _pos(x, y, largura, bpb):
    alinhada = (largura + 31) & ~31
    log = (bpb >> 2) + ((bpb >> 1) >> (bpb >> 2))
    macro = ((x >> 5) + (y >> 5) * (alinhada >> 5)) << (log + 7)
    micro = ((x & 7) + ((y & 6) << 2)) << log
    off = macro + ((micro & ~15) << 1) + (micro & 15) + ((y & 8) << (3 + log)) + ((y & 1) << 4)
    return (((off & ~511) << 3) + ((off & 448) << 2) + (off & 63) + ((y & 16) << 7)
            + (((((y & 8) >> 2) + (x >> 3)) & 3) << 6)) >> log

def _troca(d):
    a = bytearray(d)
    a[0::2], a[1::2] = d[1::2], d[0::2]
    return bytes(a)

def converter(dados, w, h, bpb, para_360):
    bw, bh = w // 4, h // 4
    assert bw % 32 == 0 and bh % 32 == 0 and len(dados) == bw * bh * bpb
    saida, usados = bytearray(len(dados)), set()
    for y in range(bh):
        for x in range(bw):
            t, l = _pos(x, y, bw, bpb), y * bw + x
            usados.add(t)
            a, b = (t, l) if para_360 else (l, t)
            saida[a * bpb:(a + 1) * bpb] = dados[b * bpb:(b + 1) * bpb]
    assert usados == set(range(bw * bh)), 'enderecamento invalido'
    return _troca(bytes(saida))
