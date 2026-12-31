"""Extrai o Playable_Catwoman_SF.xxx de uma COPIA do pacote de DLC que esteja nesta pasta.
Nao altera o pacote. Executar no Pydroid 3 (precisa do listar_dlc.py junto)."""
import os, sys

pasta = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, pasta)
from listar_dlc import arquivos

ALVO = 'Playable_Catwoman_SF.xxx'
destino = os.path.join(pasta, 'extraido', ALVO)
for n in sorted(os.listdir(pasta)):
    caminho = os.path.join(pasta, n)
    lista = arquivos(caminho) if os.path.isfile(caminho) else None
    if lista and any(x[0].split('/')[-1] == ALVO for x in lista):
        os.makedirs(os.path.dirname(destino), exist_ok=True)
        arquivos(caminho, ALVO, destino)
        with open(destino, 'rb') as f:
            ok = f.read(4) == bytes.fromhex('9e2a83c1')
        print('PRONTO' if ok else 'ERRO: conteudo inesperado', destino, os.path.getsize(destino), 'bytes')
        break
else:
    print('Nenhum pacote nesta pasta contem', ALVO)
