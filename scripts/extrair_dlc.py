"""Extrai o Playable_Catwoman_SF.xxx de uma COPIA do pacote de DLC que esteja nesta pasta.
Nao altera o pacote. Executar no Pydroid 3 (precisa do listar_dlc.py junto)."""
import os, sys

pasta = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, pasta)
from listar_dlc import arquivos

ALVO = 'Playable_Catwoman_SF.xxx'
destino = os.path.join(pasta, 'extraido', ALVO)
# procura nesta pasta e em toda a pasta acima dela e na Download do Android
locais = [pasta, os.path.dirname(os.path.dirname(pasta)), '/storage/emulated/0/Download']
vistos, achou = set(), False
for local in locais:
    for raiz, _, nomes in os.walk(local):
        for n in sorted(nomes):
            caminho = os.path.realpath(os.path.join(raiz, n))
            if caminho in vistos:
                continue
            vistos.add(caminho)
            try:
                lista = arquivos(caminho)
                if lista is None:
                    continue
                print('Pacote encontrado:', caminho, len(lista), 'arquivos')
                if achou or not any(x[0].split('/')[-1] == ALVO for x in lista):
                    continue
                os.makedirs(os.path.dirname(destino), exist_ok=True)
                arquivos(caminho, ALVO, destino)
            except (OSError, ValueError, AssertionError) as erro:
                print('Erro em', caminho, ':', erro)
                continue
            with open(destino, 'rb') as f:
                ok = f.read(4) == bytes.fromhex('9e2a83c1')
            print('PRONTO' if ok else 'ERRO: conteudo inesperado', destino, os.path.getsize(destino), 'bytes')
            achou = True
if not achou:
    print('Nao foi possivel extrair', ALVO, '- se nenhum pacote apareceu acima, copie o pacote para', pasta)
