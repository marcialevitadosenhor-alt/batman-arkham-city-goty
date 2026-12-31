"""Resume o Playable_Catwoman_SF.xxx extraido, em texto curto para colar na conversa. Somente leitura."""
import os, sys

pasta = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, pasta)
import inventario_upk as inv
from comparar_addcontent import campos

def resumir(f):
    r = inv.ler(f)
    linhas = ['ARQUIVO %s: %d objetos' % (os.path.basename(f), len(r['exports']))]
    linhas.append('MALHAS: ' + ', '.join(x['nome'] for x in r['exports'] if x['classe'] == 'SkeletalMesh'))
    linhas.append('REGISTRO:')
    linhas += list(campos(f))
    linhas.append('NOMES: ' + ', '.join(n for n in r['nomes'] if n.startswith(('Playable_', 'RAddContent'))))
    return '\n'.join(linhas)

if __name__ == '__main__':
    alvo = sys.argv[1] if len(sys.argv) > 1 else os.path.join(pasta, 'extraido', 'Playable_Catwoman_SF.xxx')
    if not os.path.isfile(alvo):
        print('Nao achei', alvo, '- execute antes o extrair_dlc.py')
    else:
        print('Analisando, aguarde...')
        texto = resumir(alvo)
        with open(os.path.join(pasta, 'resumo.txt'), 'w') as s:
            s.write(texto)
        print(texto)
