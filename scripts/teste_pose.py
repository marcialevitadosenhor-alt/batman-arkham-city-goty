#!/usr/bin/env python3
"""Diagnóstico: o jogo usa o BM_Movement de Playable_Batman_SF.xxx? Grava a pose agachada do próprio
Batman no lugar de parado, andar e correr, sem mover objetos.
Uso: python teste_pose.py Playable_Batman_SF.xxx saida_sem_compressao.xxx"""
import struct, sys
import converter_movimentos as cm
import inventario_upk as inv
from regravar import regravar

base, saida = sys.argv[1:3]
assert base != saida
r = inv.ler(base)
arq = bytearray(regravar(base)[0])
_, seqs, _, _ = cm.conjunto(r, 'BM_Movement')


def montar(origem, destino):
    """Movimento e números de 'origem'; nome, eventos e opções de 'destino' (as duas do 360)."""
    po, bloco = cm.partes(origem, '>', r['nomes'])
    pd, _ = cm.partes(destino, '>', r['nomes'])
    novas = sorted([t for t in pd if t[0] not in cm.NUMERICOS + (3,)] +
                   [t for t in po if t[0] in cm.NUMERICOS + (3,)], key=lambda t: t[1])
    return destino[:4] + b''.join(t[3] for t in novas) + bytes(10) + struct.pack('>i', len(bloco)) + bloco


for alvo in ('Stand_Idle', 'Walk_Forward', 'Walk_Slow', 'Run_Forward'):
    x = seqs[alvo]
    for fonte in ('Crouch_Idle', 'Predator_crouch_Idle', 'Cover_Idle', 'Crouch_Walk_Slow'):
        dados = montar(seqs[fonte]['dados'], x['dados'])
        if len(dados) <= x['tamanho']:
            struct.pack_into('>i', arq, x['entrada'] + 36, len(dados))
            arq[x['offset']:x['offset'] + x['tamanho']] = dados + bytes(x['tamanho'] - len(dados))
            print(alvo, '<-', fonte)
            break
    else:
        print(alvo, 'não trocado (nenhuma pose cabe)', x['tamanho'],
              {f: len(montar(seqs[f]['dados'], x['dados'])) for f in ('Crouch_Idle', 'Cover_Idle')})
assert len(arq) == len(r['dados'])
open(saida, 'wb').write(arq)
