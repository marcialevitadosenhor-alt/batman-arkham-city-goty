#!/usr/bin/env python3
"""Regrava um pacote do Xbox 360 SEM compressao e sem mudar o conteudo (teste de compatibilidade).
Uso: python regravar.py entrada.xxx pasta_de_saida   (nunca altera a entrada)"""
import os, struct, sys
import inventario_upk as inv

def regravar(entrada):
    d = open(entrada, 'rb').read()
    r = inv.ler(entrada)
    assert r['ordem'] == '>', 'apenas pacotes do Xbox 360'
    b = r['dados']
    u = lambda o, f: struct.unpack_from('>' + f, d, o)
    first = d.find(d[:4], 4)
    for o in range(40, first):
        flag, n = u(o, 'II')
        if flag == 4 and 0 < n < 200 and u(o + 16, 'i')[0] == first:
            break
    inicio = u(o + 8, 'i')[0]  # posicao do 1o bloco no arquivo descompactado
    cab = bytearray(d[:o] + bytes(8) + d[o + 8 + 16 * n:first])
    assert len(cab) == inicio, 'cabecalho inesperado: %d != %d' % (len(cab), inicio)
    # PackageFlags vem depois do nome da pasta: desliga o indicador de pacote comprimido
    p = 16 + u(12, 'i')[0]
    struct.pack_into('>I', cab, p, u(p, 'I')[0] & ~0x02000000)
    return bytes(cab) + b[inicio:], b, inicio

if __name__ == '__main__':
    entrada, pasta = sys.argv[1], sys.argv[2]
    novo, antigo, inicio = regravar(entrada)
    nome = os.path.basename(entrada)
    nome = nome[nome.find('Playable'):] if 'Playable' in nome else nome
    os.makedirs(pasta, exist_ok=True)
    saida = os.path.join(pasta, nome)
    assert os.path.abspath(saida) != os.path.abspath(entrada)
    open(saida, 'wb').write(novo)
    assert len(novo) == len(antigo) and novo[inicio:] == antigo[inicio:]
    dif = [i for i in range(inicio) if novo[i] != antigo[i]]
    print(saida, len(novo), 'bytes; dados identicos; bytes diferentes no cabecalho:', dif)
