#!/usr/bin/env python3
"""Lista os objetos de pacotes UE3 de Arkham City (PC .upk e Xbox 360 .xxx). Somente leitura.
Uso: python inventario_upk.py arquivo [...]   (pacotes LZO: pip install lzallright)"""
import collections, os, struct, sys, zlib
import lzx

def ler(path):
    d = open(path, 'rb').read()
    e = '>' if d[:4] == bytes.fromhex('9e2a83c1') else '<'
    u = lambda b, o, f: struct.unpack_from(e + f, b, o)
    if not u(d, 16 + abs(u(d, 12, 'i')[0]), 'I')[0] & 0x02000000:
        flag, b = 0, d  # pacote sem compressao
    else:
        first = d.find(d[:4], 4)
        for o in range(40, first):
            flag, n = u(d, o, 'II')
            if flag in (1, 2, 4) and 0 < n < 200 and o + 8 + 16 * n <= first and u(d, o + 16, 'i')[0] == first:
                break
        else:
            raise ValueError('tabela de blocos nao encontrada')
        chunks = [u(d, o + 8 + 16 * i, '4i') for i in range(n)]
        b = bytearray(max(a + s for a, s, _, _ in chunks))
        b[:chunks[0][0]] = d[:chunks[0][0]]
        for uo, us, co, _ in chunks:
            bs = u(d, co, '4i')[1]
            nb = (us + bs - 1) // bs
            p, out = co + 16 + 8 * nb, uo
            for i in range(nb):
                cs, size = u(d, co + 16 + 8 * i, '2i')
                raw = d[p:p + cs]
                if flag == 4:
                    r = lzx.decompress(raw, size)
                elif flag == 2:
                    import lzallright
                    r = lzallright.LZOCompressor().decompress(raw, size)
                else:
                    r = zlib.decompress(raw)
                assert len(r) == size
                b[out:out + size] = r
                p, out = p + cs, out + size
    b = bytes(b)
    ver, lic = u(b, 4, 'HH') if e == '<' else u(b, 4, 'HH')[::-1]
    h = 16 + u(b, 12, 'i')[0]
    _, nc, no, ec, eo, ic, io, _ = u(b, h, 'I7i')
    names, p = [], no
    for _ in range(nc):
        l = u(b, p, 'i')[0]
        p += 4
        if l > 0:
            names.append(b[p:p + l - 1].decode('latin1'))
            p += l
        else:
            names.append(b[p:p - 2 * l - 2].decode('utf-16le' if e == '<' else 'utf-16be'))
            p += -2 * l
        p += 8
    imps = [names[u(b, io + 28 * i + 20, 'i')[0]] for i in range(ic)]
    cont, p, exports = collections.Counter(), eo, []
    for _ in range(ec):
        cls, gen = u(b, p, 'i')[0], u(b, p + 48, 'i')[0]
        assert 0 <= gen < 50
        classe = 'Class' if cls == 0 else imps[-cls - 1] if cls < 0 else 'export'
        exports.append(dict(classe=classe, nome=names[u(b, p + 12, 'i')[0]], offset=u(b, p + 40, 'i')[0], tamanho=u(b, p + 36, 'i')[0]))
        p += 72 + 4 * gen
        cont[classe] += 1
    return dict(plataforma='Xbox 360' if e == '>' else 'PC', versao=(ver, lic),
                compressao={0: 'nenhuma', 1: 'zlib', 2: 'LZO', 4: 'LZX'}[flag], objetos=cont,
                dados=b, ordem=e, nomes=names, imports=imps, exports=exports)

if __name__ == '__main__':
    for f in sys.argv[1:]:
        r = ler(f)
        print(os.path.basename(f), r['plataforma'], r['versao'], r['compressao'], sum(r['objetos'].values()), 'objetos')
        for k, v in r['objetos'].most_common(12):
            print('   ', v, k)
