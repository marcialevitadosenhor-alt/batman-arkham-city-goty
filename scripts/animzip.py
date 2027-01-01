"""Troca a ordem de bytes do bloco AnimZip (animações do Batman: Arkham City), PC <-> Xbox 360.

O formato do bloco foi documentado pelo UE Viewer de Konstantin Nosov
(Unreal/GameSpecific/UnMeshBatman.cpp, licença MIT): https://github.com/gildor2/UEViewer
"""
import struct


def converter(b, origem='<'):
    destino = '>' if origem == '<' else '<'
    s = bytearray(b)
    feitos = set()

    def trocar(pos, tam, qtd=1):
        for k in range(qtd):
            p = pos + k * tam
            if p in feitos:
                continue
            if p + tam > len(b):
                raise ValueError('fora do bloco: %d' % p)
            s[p:p + tam] = b[p:p + tam][::-1]
            feitos.add(p)

    cab = struct.unpack_from(origem + '6i', b, 0)
    unica_r, unica_t, n_r, o_r, n_t, o_t = cab
    trocar(0, 4, 6)
    faixas = [(True, unica_r)] if unica_r >= 0 else []
    faixas += [(False, unica_t)] if unica_t >= 0 else []
    faixas += [(True, o_r + 12 * i) for i in range(n_r)]
    faixas += [(False, o_t + 12 * i) for i in range(n_t)]
    for eh_rot, p in faixas:
        codec, ossos, chaves, info, dados = struct.unpack_from(origem + 'BBHii', b, p)
        trocar(p + 2, 2)
        trocar(p + 4, 4, 2)
        total = ossos * chaves
        intervalo = info + ossos
        if eh_rot:
            # só o FixedAxis_16 usa inteiros na ordem da plataforma;
            # os demais são lidos byte a byte
            if codec == 5:
                trocar(dados, 2, total)
            elif codec > 6:
                raise ValueError('codec de rotação %d' % codec)
        elif codec == 0:
            trocar(dados, 4, total * 4)
        elif codec == 1:
            trocar(dados, 4, total * 3)
        elif codec in (2, 3):
            trocar(intervalo, 4, ossos * 6)
            if codec == 2:
                trocar(dados, 2, total * 3)
        else:
            raise ValueError('codec de translação %d' % codec)
    return bytes(s)
