#!/usr/bin/env python3
"""Teste 02: usa um pacote do 360 que tem as malhas do Coringa como base e acrescenta o registro
RAddContentPlayerCharacterMesh que o jogo procura em Playable_Catwoman_Std_SF. Experimental.
Uso: python trocar_malha.py CV_Clayface_Joker.xxx Playable_Catwoman_Std_SF.xxx pasta_de_saida"""
import os, struct, sys
import inventario_upk as inv
from regravar import regravar

def u(b, o, f):
    return struct.unpack_from('>' + f, b, o)

def entradas_export(b, eo, n):
    p = eo
    for _ in range(n):
        size = 72 + 4 * u(b, p + 48, 'i')[0]
        yield bytearray(b[p:p + size])
        p += size

def montar(base, modelo, saida):
    cv, cat = inv.ler(base), inv.ler(modelo)
    arq = bytearray(regravar(base)[0])
    b = cv['dados']
    h = 16 + u(b, 12, 'i')[0]
    _, nc, no, ec, eo, ic, io, dep = u(b, h, 'I7i')

    # tabela de nomes (copiada, com o pacote principal renomeado)
    nomes, p = [], no
    for _ in range(nc):
        l = u(b, p, 'i')[0]
        assert l > 0
        nomes.append([b[p + 4:p + 4 + l - 1].decode('latin1'), b[p + 4 + l:p + 12 + l]])
        p += 12 + l
    flags_nome = nomes[0][1]
    def nome(s):
        for i, (n, _) in enumerate(nomes):
            if n == s:
                return i
        nomes.append([s, flags_nome])
        return len(nomes) - 1
    principal = [n for n, _ in nomes].index(os.path.basename(base).split('-')[-1][:-4])
    arquivo = os.path.basename(modelo)
    arquivo = arquivo[arquivo.index('Playable_'):-4]  # ex.: Playable_Catwoman_Std_1_SF
    nomes[principal][0] = arquivo

    imps = bytearray(b[io:io + 28 * ic])
    bmgame = next(-k - 1 for k in range(ic) if nomes[u(imps, 28 * k + 20, 'i')[0]][0] == 'BmGame')
    imps += struct.pack('>7i', nome('Core'), 0, nome('Class'), 0, bmgame, nome('RAddContentPlayerCharacterMesh'), 0)
    classe = -(ic + 1)

    exps = list(entradas_export(b, eo, ec))
    cat_h = 16 + u(cat['dados'], 12, 'i')[0]
    cat_exps = list(entradas_export(cat['dados'], u(cat['dados'], cat_h + 16, 'i')[0], len(cat['exports'])))
    modelo_obj = next(k for k, x in enumerate(cat['exports']) if x['classe'] == 'RAddContentPlayerCharacterMesh')
    obj = cat_exps[modelo_obj]
    pacote = cat_exps[u(obj, 8, 'i')[0] - 1]
    malha = {x['nome']: k + 1 for k, x in enumerate(cv['exports']) if x['classe'] == 'SkeletalMesh'}
    # NetIndex -1; campo 0x2c = cabeca e 0x30 = corpo [hipotese]; sem ragdoll
    dados = struct.pack('>i', -1) + struct.pack('>HHi', 0x10, 0x2c, malha['Joker_Head_Skin']) \
        + struct.pack('>HHi', 0x10, 0x30, malha['Joker_Body_Skin']) + struct.pack('>H', 0)

    pos_dados = len(arq)
    arq += dados
    # a classe 'Package' precisa usar o indice de importacao do pacote base, nao o do modelo
    classe_pacote = u(exps[next(k for k, x in enumerate(cv['exports']) if x['classe'] == 'Package')], 0, 'i')[0]
    struct.pack_into('>i', pacote, 0, classe_pacote)
    struct.pack_into('>iii', pacote, 8, 0, nome(arquivo[:-3]), 0)
    struct.pack_into('>ii', pacote, 36, 0, 0)
    struct.pack_into('>iii', obj, 0, classe, 0, 0)
    struct.pack_into('>iii', obj, 8, ec + 1, nome(arquivo[:-3]), 0)
    struct.pack_into('>ii', obj, 36, len(dados), pos_dados)
    exps += [pacote, obj]

    nova_no = len(arq)
    for s, fl in nomes:
        arq += struct.pack('>i', len(s) + 1) + s.encode('latin1') + b'\0' + fl
    nova_io = len(arq)
    arq += imps
    nova_eo = len(arq)
    arq += b''.join(exps)
    nova_dep = len(arq)
    arq += b[dep:dep + 4 * ec] + bytes(8)
    struct.pack_into('>6i', arq, h + 4, len(nomes), nova_no, ec + 2, nova_eo, ic + 1, nova_io)
    struct.pack_into('>i', arq, h + 28, nova_dep)
    struct.pack_into('>i', arq, 8, len(arq))
    open(saida, 'wb').write(arq)

if __name__ == '__main__':
    base, modelo, pasta = sys.argv[1:4]
    os.makedirs(pasta, exist_ok=True)
    saida = os.path.join(pasta, modelo[modelo.index('Playable_'):])
    assert os.path.abspath(saida) not in (os.path.abspath(base), os.path.abspath(modelo))
    montar(base, modelo, saida)
    print(saida, os.path.getsize(saida), 'bytes')
