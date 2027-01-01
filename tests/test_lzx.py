"""Ida e volta do compactador LZX com dados sinteticos."""
import os, random, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'scripts'))
from lzx import decompress
from lzx_compactar import compactar

random.seed(1)
casos = [b'a', bytes(131072), os.urandom(70000), b'batman arkham city ' * 5000,
         bytes(random.choice(b'abcd') for _ in range(100001))]
for d in casos:
    c = compactar(d)
    assert decompress(c, len(d)) == d, len(d)
    print('ok', len(d), len(c))
