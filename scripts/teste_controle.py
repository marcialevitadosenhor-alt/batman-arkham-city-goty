#!/usr/bin/env python3
"""Controle: mantém o conteúdo original e recomprime com o nosso compactador apenas os blocos que um
pacote modificado alterou. Se travar, o erro está na compressão; se carregar, está no conteúdo.
Uso: python teste_controle.py original.xxx modificado.xxx saida.xxx"""
import sys
import inventario_upk as inv
from comprimir_pacote import comprimir
from regravar import regravar

base, modificado, saida = sys.argv[1:4]
assert saida not in (base, modificado)
a, b = inv.ler(base)['dados'], inv.ler(modificado)['dados']
cru = bytes(regravar(base)[0])
assert len(a) == len(b) == len(cru)

# inícios dos blocos do original que diferem no pacote modificado
d = open(base, 'rb').read()
import struct
from comprimir_pacote import blocos_originais
first = d.find(d[:4], 4)
for o in range(40, first):
    flag, n = struct.unpack_from('>II', d, o)
    if flag == 4 and 0 < n < 200 and struct.unpack_from('>i', d, o + 16)[0] == first:
        break
alterados = {ini for ini, tam in blocos_originais(d, o, n) if a[ini:ini + tam] != b[ini:ini + tam]}

open(saida + '.sem', 'wb').write(cru)
novo, m, inicio = comprimir(base, saida + '.sem', alterados)
open(saida, 'wb').write(novo)
import os
os.remove(saida + '.sem')
assert inv.ler(saida)['dados'][inicio:] == a[inicio:], 'conteudo diferente do original'
print(len(alterados), 'blocos recomprimidos;', len(novo), 'bytes; conteudo igual ao original')
