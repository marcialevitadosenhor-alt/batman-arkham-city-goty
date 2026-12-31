"""Teste com dados sinteticos: ida e volta da conversao de textura. Uso: python tests/test_textura.py"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'scripts'))
from textura360 import converter

for w, h, bpb in [(128, 128, 8), (128, 128, 16), (256, 256, 8), (512, 512, 16), (512, 256, 8)]:
    d = os.urandom(w * h // 16 * bpb)
    c = converter(d, w, h, bpb, True)
    assert c != d and converter(c, w, h, bpb, False) == d, (w, h, bpb)
    print('ok', w, h, bpb)
