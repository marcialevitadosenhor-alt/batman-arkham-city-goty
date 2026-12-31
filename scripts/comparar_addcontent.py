#!/usr/bin/env python3
"""Mostra os campos dos objetos RAddContent* (PC ou Xbox 360). Somente leitura.
Formato deduzido dos arquivos (formato compacto de Arkham City): NetIndex, depois
(tipo u16, posicao u16, valor i32) e tipo 0 no fim. O tipo 0x10 e lido como referencia a objeto e tipo 6 como nome [hipotese].
Uso: python comparar_addcontent.py pacote [...]"""
import os, struct, sys
import inventario_upk as inv

def campos(path):
    r = inv.ler(path)
    b, e, ex, imp = r['dados'], r['ordem'], r['exports'], r['imports']
    def ref(i):
        if 0 < i <= len(ex):
            return '%s (%s)' % (ex[i - 1]['nome'], ex[i - 1]['classe'])
        return imp[-i - 1] + ' (importado)' if 0 < -i <= len(imp) else str(i)
    for x in ex:
        if not x['classe'].startswith('RAddContent'):
            continue
        yield '%s (%s), %d bytes' % (x['nome'], x['classe'], x['tamanho'])
        p, fim = x['offset'] + 4, x['offset'] + x['tamanho']
        while p + 2 <= fim:
            tipo = struct.unpack_from(e + 'H', b, p)[0]
            if tipo == 6:
                pos, nome, num = struct.unpack_from(e + 'Hii', b, p + 2)
                yield '    posicao 0x%02x -> nome %s%s' % (pos, r['nomes'][nome], '_%d' % (num - 1) if num else '')
                p += 12
                continue
            if tipo != 0x10:
                yield '    fim' if tipo == 0 else '    tipo 0x%x nao decodificado' % tipo
                break
            pos, val = struct.unpack_from(e + 'Hi', b, p + 2)
            yield '    posicao 0x%02x -> %s' % (pos, ref(val))
            p += 8

if __name__ == '__main__':
    for f in sys.argv[1:]:
        print('==', os.path.basename(f).split('-')[-1])
        print('\n'.join(campos(f)))
