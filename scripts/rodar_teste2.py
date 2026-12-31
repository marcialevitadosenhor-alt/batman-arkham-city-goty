"""Gera o arquivo do Teste 02 sem digitar comandos (ex.: Pydroid 3 no Android).
Coloque nesta pasta CV_Clayface_Joker.xxx e o Playable_Catwoman_Std_SF.xxx ORIGINAL e aperte executar."""
import os, sys

pasta = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, pasta)
from trocar_malha import montar

base = os.path.join(pasta, 'CV_Clayface_Joker.xxx')
modelo = os.path.join(pasta, 'Playable_Catwoman_Std_SF.xxx')
faltam = [os.path.basename(f) for f in (base, modelo) if not os.path.isfile(f)]
if faltam:
    print('Faltam na pasta', pasta, ':', ', '.join(faltam))
elif os.path.getsize(modelo) != 458752:
    print('O Playable_Catwoman_Std_SF.xxx nao e o original (deve ter 458752 bytes).')
else:
    destino = os.path.join(pasta, 'saida')
    os.makedirs(destino, exist_ok=True)
    saida = os.path.join(destino, 'Playable_Catwoman_Std_SF.xxx')
    montar(base, modelo, saida)
    print('PRONTO:', saida, os.path.getsize(saida), 'bytes')
