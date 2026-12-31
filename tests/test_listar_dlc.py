"""Teste com um pacote STFS sintetico (nao usa dados do jogo)."""
import os, struct, sys, tempfile
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'scripts'))
from listar_dlc import arquivos

h = bytearray(0xA000)
h[:4] = b'LIVE'
struct.pack_into('>I', h, 0x340, 0x971A)
h[0x37B] = 1
struct.pack_into('<H', h, 0x37C, 1)

def entrada(nome, pasta, pai, tam):
    e = bytearray(0x40)
    e[:len(nome)] = nome
    e[0x28] = len(nome) | (0x80 if pasta else 0)
    struct.pack_into('>hI', e, 0x32, pai, tam)
    return e

tabela = entrada(b'Cooked', True, -1, 0) + entrada(b'Playable_Catwoman_Std_SF.xxx', False, 0, 458752)
with tempfile.TemporaryDirectory() as d:
    p = os.path.join(d, 'pacote')
    open(p, 'wb').write(bytes(h) + bytes(0x1000) + tabela.ljust(0x1000, b'\0'))  # 1 bloco de hash + tabela
    assert arquivos(p) == [('Cooked/Playable_Catwoman_Std_SF.xxx', 458752)]
with tempfile.TemporaryDirectory() as d:
    dados = os.urandom(5000)
    e = entrada(b'x.xxx', False, -1, len(dados))
    e[0x28] |= 0x40
    e[0x2F:0x32] = (1).to_bytes(3, 'little')
    p, s = os.path.join(d, 'pacote'), os.path.join(d, 'x')
    open(p, 'wb').write(bytes(h) + bytes(0x1000) + bytes(e).ljust(0x1000, b'\0') + dados.ljust(0x2000, b'\0'))
    arquivos(p, 'x.xxx', s)
    assert open(s, 'rb').read() == dados
print('ok')
