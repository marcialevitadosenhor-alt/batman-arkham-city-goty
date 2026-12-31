"""Lista o conteudo de um pacote de DLC do Xbox 360 (STFS: CON/LIVE/PIRS). SOMENTE LEITURA.
Coloque uma COPIA do pacote na mesma pasta deste script e execute (ex.: Pydroid 3)."""
import os, struct

def arquivos(caminho, extrair=None, destino=None):
    """Lista (nome, tamanho). Se 'extrair' for um nome de arquivo, grava uma copia dele em 'destino'."""
    with open(caminho, 'rb') as f:
        h = f.read(0x1000)
        if h[:4] not in (b'CON ', b'LIVE', b'PIRS'):
            return None
        base = (struct.unpack_from('>I', h, 0x340)[0] + 0xFFF) & 0xFFFFF000
        desloc = ~h[0x37B] & 1
        nblocos = struct.unpack_from('<H', h, 0x37C)[0]
        primeiro = int.from_bytes(h[0x37E:0x381], 'little')

        def posicao(n):  # pula os blocos de tabela de hash
            r = n + (((n + 0xAA) // 0xAA) << desloc)
            if n >= 0xAA:
                r += ((n + 0x70E4) // 0x70E4) << desloc
            if n >= 0x70E4:
                r += 1 << desloc
            return base + 0x1000 * r

        entradas = []
        for i in range(nblocos):  # tabela de arquivos em blocos seguidos
            f.seek(posicao(primeiro + i))
            bloco = f.read(0x1000)
            for o in range(0, len(bloco), 0x40):
                e = bloco[o:o + 0x40]
                if len(e) < 0x40 or not e[0x28] & 0x3F:
                    continue
                nome = e[:e[0x28] & 0x3F].decode('latin1')
                pai, tam = struct.unpack_from('>hI', e, 0x32)
                entradas.append((nome, pai, bool(e[0x28] & 0x80), tam))
                if nome == extrair and not e[0x28] & 0x80:
                    if not e[0x28] & 0x40:
                        raise ValueError(nome + ': blocos fora de ordem, extracao nao suportada')
                    inicio, resta, atual = int.from_bytes(e[0x2F:0x32], 'little'), tam, f.tell()
                    with open(destino, 'wb') as s:
                        for k in range((tam + 0xFFF) // 0x1000):
                            f.seek(posicao(inicio + k))
                            parte = f.read(min(0x1000, resta))
                            s.write(parte)
                            resta -= len(parte)
                    assert resta == 0 and os.path.getsize(destino) == tam, 'arquivo incompleto'
                    f.seek(atual)

    def completo(k):
        nome, pai = entradas[k][0], entradas[k][1]
        return completo(pai) + '/' + nome if 0 <= pai < k else nome

    return [(completo(k), e[3]) for k, e in enumerate(entradas) if not e[2]]

if __name__ == '__main__':
    pasta = os.path.dirname(os.path.abspath(__file__))
    linhas = []
    for n in sorted(os.listdir(pasta)):
        caminho = os.path.join(pasta, n)
        lista = arquivos(caminho) if os.path.isfile(caminho) else None
        if lista is None:
            continue
        linhas.append('PACOTE %s (%d bytes), %d arquivos' % (n, os.path.getsize(caminho), len(lista)))
        mulher = [x for x in lista if 'catwoman' in x[0].lower()]
        linhas.append('Arquivos com Catwoman: %d' % len(mulher))
        linhas += ['  %s  %d' % x for x in mulher]
        with open(os.path.join(pasta, 'lista_dlc.txt'), 'w') as s:
            s.write('\n'.join(linhas + ['', 'TODOS:'] + ['  %s  %d' % x for x in lista]))
    print('\n'.join(linhas) if linhas else 'Nenhum pacote de DLC encontrado nesta pasta.')
