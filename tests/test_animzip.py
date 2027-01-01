"""Confere o conversor com arquivos do próprio usuário (não vão para o repositório):
os movimentos BM_Movement do PC, convertidos, têm de ficar idênticos aos do Xbox 360.
Uso: python tests/test_animzip.py Playable_Joker_SF.upk Playable_Batman_SF.xxx"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'scripts'))
import converter_movimentos as cm
import inventario_upk as inv

rm, rx = inv.ler(sys.argv[1]), inv.ler(sys.argv[2])
_, pc, ossos_pc, _ = cm.conjunto(rm, 'BM_Movement')
_, x360, ossos_x, _ = cm.conjunto(rx, 'BM_Movement')
assert ossos_pc == ossos_x
mapa = list(range(len(ossos_x)))
iguais, dif = 0, []
for n in sorted(pc.keys() & x360.keys()):
    novo = cm.juntar(pc[n]['dados'], rm['nomes'], x360[n]['dados'], rx['nomes'], rx['nomes'].index, mapa)
    if novo == x360[n]['dados']:
        iguais += 1
    else:
        dif.append((n, len(novo), len(x360[n]['dados'])))
print(iguais, 'idênticos;', len(dif), 'diferentes', dif[:8])
