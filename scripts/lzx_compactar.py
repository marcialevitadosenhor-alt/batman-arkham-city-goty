"""Compactador LZX (blocos 'verbatim' e 'aligned') no formato de quadros do Xbox 360 (XMemCompress).
Ate 4 blocos por quadro de 32 KB. Verificado contra o descompactador lzx.py."""
import heapq, struct
from lzx import BASE, EXTRA

def huffman(freq, limite):
    freq = list(freq)
    usados = [i for i, f in enumerate(freq) if f]
    for i in range(len(freq)):  # o codigo precisa ter pelo menos 2 simbolos
        if len(usados) >= 2:
            break
        if not freq[i]:
            freq[i] = 1
            usados.append(i)
    while True:
        h = [(f, i, (i,)) for i, f in enumerate(freq) if f]
        heapq.heapify(h)
        lens, n = [0] * len(freq), len(freq)
        while len(h) > 1:
            a, b = heapq.heappop(h), heapq.heappop(h)
            for s in a[2] + b[2]:
                lens[s] += 1
            n += 1
            heapq.heappush(h, (a[0] + b[0], n, a[2] + b[2]))
        if max(lens) <= limite:
            return lens
        freq = [(f + 1) // 2 for f in freq]

def codigos(lens):
    saida, c = [0] * len(lens), 0
    for tam in range(1, 17):
        for s, l in enumerate(lens):
            if l == tam:
                saida[s] = c
                c += 1
        c <<= 1
    return saida

class Bits:
    def __init__(s):
        s.v, s.n, s.o = 0, 0, bytearray()
    def por(s, val, k):
        s.v, s.n = (s.v << k) | val, s.n + k
        while s.n >= 16:
            s.n -= 16
            w = (s.v >> s.n) & 0xFFFF
            s.o += bytes((w & 255, w >> 8))
        s.v &= (1 << s.n) - 1
    def alinhar(s):
        if s.n:
            s.por(0, 16 - s.n)

def arvore(bits, novo, antigo):
    """Grava os comprimentos 'novo' como diferencas em relacao a 'antigo' (pre-arvore)."""
    itens, i = [], 0
    while i < len(novo):
        z = i
        while z < len(novo) and not novo[z]:
            z += 1
        if z - i >= 20:
            k = min(z - i, 51); itens.append((18, k - 20, 5)); i += k
        elif z - i >= 4:
            k = min(z - i, 19); itens.append((17, k - 4, 4)); i += k
        else:
            itens.append(((antigo[i] - novo[i]) % 17, 0, 0)); i += 1
    f = [0] * 20
    for s, _, _ in itens:
        f[s] += 1
    l = huffman(f, 15)
    c = codigos(l)
    for x in l:
        bits.por(x, 4)
    for s, extra, k in itens:
        bits.por(c[s], l[s])
        if k:
            bits.por(extra, k)

def candidatos(d, ini, fim, tabela, ant):
    """Para cada posicao, as melhores copias (tamanho crescente, menor distancia)."""
    saida, pular = [], 0
    for p in range(ini, fim):
        lista, melhor, maximo = [], 2, min(257, fim - p)
        if p + 3 <= len(d):
            chave = d[p:p + 3]
            q, voltas = tabela.get(chave, -1), 8 if pular else 800
            while maximo >= 3 and q >= 0 and voltas and p - q <= 131000:
                if d[q + melhor] == d[p + melhor]:
                    n = 0
                    while n < maximo and d[q + n] == d[p + n]:
                        n += 1
                    if n > melhor:
                        melhor = n
                        lista.append((n, p - q))
                        if n == maximo:
                            break
                q, voltas = ant[q], voltas - 1
            ant[p] = tabela.get(chave, -1)
            tabela[chave] = p
        pular = max(pular - 1, melhor if melhor > 64 else 0)
        saida.append(lista)
    return saida

def posicao_slot(v):
    e = v.bit_length() - 2
    return v if v < 4 else 2 * e + 2 + ((v >> e) & 1) if v < 262144 else 36

def analisar(d, ini, fim, cand, R0, custo_m, custo_l):
    """Escolhe a sequencia de menor custo estimado (programacao dinamica)."""
    n = fim - ini
    custo, veio, Rs = [1 << 30] * (n + 1), [None] * (n + 1), [None] * (n + 1)
    custo[0], Rs[0] = 0, tuple(R0)
    i = 0
    while i < n:
        c, R, p = custo[i], Rs[i], ini + i
        v = c + custo_m[d[p]]
        if v < custo[i + 1]:
            custo[i + 1], veio[i + 1], Rs[i + 1] = v, (1, 0), R
        maximo, longo = min(257, n - i), (0, 0)
        opcoes = []
        for slot in range(3):
            dist, k = R[slot], 0
            if dist <= p:
                while k < maximo and d[p + k - dist] == d[p + k]:
                    k += 1
            if k >= 2:
                opcoes.append((2, k, dist, slot, 0))
        ult = 2
        for tam, dist in cand[i]:
            if dist not in R:
                slot = posicao_slot(dist + 2)
                opcoes.append((ult + 1, tam, dist, slot, EXTRA[slot]))
            ult = tam
        for menor, maior, dist, slot, extra in opcoes:
            if maior > longo[0]:
                longo = (maior, dist)
            if slot < 3:
                l = list(R)
                l[0], l[slot] = l[slot], l[0]
                novoR = tuple(l)
            else:
                novoR = (dist, R[0], R[1])
            for tam in range(menor if maior <= 64 else maior, maior + 1):
                cab = tam - 2 if tam < 9 else 7
                v = c + custo_m[256 + slot * 8 + cab] + extra + (custo_l[tam - 9] if cab == 7 else 0)
                if v < custo[i + tam]:
                    custo[i + tam], veio[i + tam], Rs[i + tam] = v, (tam, dist), novoR
        if longo[0] > 64:  # copia longa: usa direto
            j = i + longo[0]
            custo[i + 1:j] = [1 << 30] * (j - i - 1)
            veio[i + 1:j] = [None] * (j - i - 1)
            i = j
        else:
            i += 1
    seq, i = [], n
    while i:
        tam, dist = veio[i]
        i -= tam
        seq.append((tam, dist) if dist else (d[ini + i], 0))
    return seq[::-1]

def codificar(seq, R):
    saida, fm, fl = [], [0] * 528, [0] * 249
    for a, dist in seq:
        if not dist:
            saida.append((a, None, 0, 0)); fm[a] += 1
            continue
        extra, k = 0, 0
        if dist in R:
            slot = R.index(dist)
            R[0], R[slot] = R[slot], R[0]
        else:
            v = dist + 2
            slot = posicao_slot(v)
            extra, k = v - BASE[slot], EXTRA[slot]
            R[:] = [dist, R[0], R[1]]
        cab = min(a - 2, 7)
        sym = 256 + slot * 8 + cab
        comp = a - 9 if cab == 7 else None
        fm[sym] += 1
        if comp is not None:
            fl[comp] += 1
        saida.append((sym, comp, extra, k))
    return saida, fm, fl

def bloco(b, toks, R, ma, la):
    seq, fm, fl = codificar(toks, R)
    mn, ln = huffman(fm, 16), huffman(fl, 16)
    mc, lc = codigos(mn), codigos(ln)
    fa = [0] * 8
    for _, _, extra, k in seq:
        if k >= 3:
            fa[extra & 7] += 1
    an = huffman(fa, 7)
    ac = codigos(an)
    alinhado = sum(f * an[i] for i, f in enumerate(fa)) + 24 < 3 * sum(fa)
    b.por(2 if alinhado else 1, 3)
    b.por(sum(a if dist else 1 for a, dist in toks), 24)
    if alinhado:
        for x in an:
            b.por(x, 3)
    arvore(b, mn[:256], ma[:256])
    arvore(b, mn[256:], ma[256:])
    arvore(b, ln, la)
    for sym, comp, extra, k in seq:
        b.por(mc[sym], mn[sym])
        if comp is not None:
            b.por(lc[comp], ln[comp])
        if alinhado and k >= 3:
            if k > 3:
                b.por(extra >> 3, k - 3)
            b.por(ac[extra & 7], an[extra & 7])
        elif k:
            b.por(extra, k)
    return mn, ln

def compactar(d):
    saida, tabela, ant = bytearray(), {}, [-1] * len(d)
    R, ma, la = [1, 1, 1], [0] * 528, [0] * 249
    for ini in range(0, len(d), 32768):
        fim = min(ini + 32768, len(d))
        cand = candidatos(d, ini, fim, tabela, ant)
        custo_m = [8] * 256 + [10] * 272
        custo_l = [8] * 249
        for _ in range(3):  # cada passada usa os custos da anterior
            Rt = list(R)
            seq, fm, fl = codificar(analisar(d, ini, fim, cand, R, custo_m, custo_l), Rt)
            custo_m = [x or 13 for x in huffman(fm, 16)]
            custo_l = [x or 10 for x in huffman(fl, 16)]
        Rant, R = list(R), Rt
        seq_tok = analisar(d, ini, fim, cand, Rant, custo_m, custo_l)
        R = list(Rant)
        codificar(seq_tok, R)
        # testa o quadro como 1, 2 ou 4 blocos e fica com o menor
        melhor = None
        for partes in (1, 2, 4):
            b = Bits()
            if ini == 0:
                b.por(0, 1)
            a_m, a_l = ma, la
            Rb = list(Rant)
            passo = (len(seq_tok) + partes - 1) // partes
            for k in range(0, len(seq_tok), passo):
                a_m, a_l = bloco(b, seq_tok[k:k + passo], Rb, a_m, a_l)
            if melhor is None or len(b.o) * 16 + b.n < melhor[0]:
                melhor = (len(b.o) * 16 + b.n, b, a_m, a_l)
        _, b, ma, la = melhor
        b.alinhar()
        u, c = fim - ini, len(b.o)
        saida += (struct.pack('>H', c) if u == 32768 else b'\xff' + struct.pack('>HH', u, c)) + b.o
    return bytes(saida) + bytes(9)  # todos os blocos originais vistos terminam com 9 bytes
