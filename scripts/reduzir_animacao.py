"""Reduz os quadros-chave de um bloco AnimZip (big-endian) até caber num tamanho máximo.
Mantém o primeiro e o último quadro e escolhe os demais igualmente espaçados."""
import struct

TAM_ROT = {0: 6, 1: 5, 2: 4, 3: 3, 4: 2, 5: 2, 6: 1}
TAM_TRA = {0: 16, 1: 12, 2: 6, 3: 3}
INTERVALO_ROT = {0: 0, 1: 0, 2: 10, 3: 10, 4: 10, 5: 3, 6: 3}  # bytes por osso
INTERVALO_TRA = {0: 0, 1: 0, 2: 24, 3: 24}


def faixas(b):
    ur, ut, nr, o_r, nt, o_t = struct.unpack_from('>6i', b, 0)
    lista = [(True, ur)] if ur >= 0 else []
    lista += [(False, ut)] if ut >= 0 else []
    lista += [(True, o_r + 12 * i) for i in range(nr)]
    lista += [(False, o_t + 12 * i) for i in range(nt)]
    saida = []
    for rot, p in lista:
        codec, ossos, chaves, info, dados = struct.unpack_from('>BBHii', b, p)
        saida.append(dict(rot=rot, pos=p, codec=codec, ossos=ossos, chaves=chaves, info=info, dados=dados,
                          tam=(TAM_ROT if rot else TAM_TRA)[codec],
                          intervalo=(INTERVALO_ROT if rot else INTERVALO_TRA)[codec]))
    return saida


def reconstruir(b, limite):
    """Novo bloco em que nenhuma faixa tem mais que 'limite' quadros-chave.

    O bloco é compacto: cabeçalho, descritores das faixas únicas e, depois, trechos em sequência
    (as duas tabelas de descritores ficam no meio deles). Os trechos são regravados na mesma ordem."""
    fs = faixas(b)
    ur, ut, nr, o_r, nt, o_t = struct.unpack_from('>6i', b, 0)
    inicio = 24 + 12 * ((ur >= 0) + (ut >= 0))
    trechos = {inicio_: bytearray(b[inicio_:inicio_ + 12 * q]) for inicio_, q in ((o_r, nr), (o_t, nt)) if q}
    for f in fs:
        n, o, t = f['chaves'], f['ossos'], f['tam']
        k = min(n, limite)
        linhas = [round(i * (n - 1) / (k - 1)) for i in range(k)] if k < n else range(n)
        f['novas'] = k
        trechos[f['info']] = bytearray(b[f['info']:f['info'] + o * (1 + f['intervalo'])])
        trechos[f['dados']] = bytearray(b''.join(
            b[f['dados'] + o * t * i:f['dados'] + o * t * (i + 1)] for i in linhas))
    novo, p = {}, inicio
    for antigo in sorted(trechos):
        novo[antigo] = p
        p += len(trechos[antigo])

    cab = bytearray(b[:inicio])
    for f in fs:
        if f['pos'] < inicio:
            alvo, q = cab, f['pos']
        else:
            tabela = o_r if o_r <= f['pos'] < o_r + 12 * nr else o_t
            alvo, q = trechos[tabela], f['pos'] - tabela
        struct.pack_into('>Hii', alvo, q + 2, f['novas'], novo[f['info']], novo[f['dados']])
    if nr:
        struct.pack_into('>i', cab, 12, novo[o_r])
    if nt:
        struct.pack_into('>i', cab, 20, novo[o_t])
    return bytes(cab) + b''.join(trechos[a] for a in sorted(trechos))


def ajustar(b, maximo):
    """Bloco com no máximo 'maximo' bytes e o limite de quadros-chave usado."""
    for limite in range(max(f['chaves'] for f in faixas(b)), 1, -1):
        novo = reconstruir(b, limite)
        if len(novo) <= maximo:
            return novo, limite
    raise ValueError('não cabe nem com 2 quadros-chave')
