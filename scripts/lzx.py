import struct
EXTRA=[0,0,0,0]+[i for i in range(1,17) for _ in (0,1)]
BASE=[0]
for e in EXTRA[:-1]: BASE.append(BASE[-1]+(1<<e))
class Bits:
    def __init__(s,d): s.d=d; s.p=0; s.b=0; s.n=0
    def fill(s,k):
        while s.n<k:
            w=s.d[s.p:s.p+2].ljust(2,b'\0'); s.p+=2
            s.b=(s.b<<16)|w[0]|(w[1]<<8); s.n+=16
    def peek(s,k): s.fill(k); return (s.b>>(s.n-k))&((1<<k)-1)
    def drop(s,k): s.n-=k; s.b&=(1<<s.n)-1
    def get(s,k):
        if not k: return 0
        v=s.peek(k); s.drop(k); return v
    def align(s): s.drop(s.n%16)
def table(lens):
    m=max(lens) or 1; t=[None]*(1<<m); code=0
    for L in range(1,m+1):
        for sym,l in enumerate(lens):
            if l==L:
                start=code<<(m-L); t[start:start+(1<<(m-L))]=[(sym,L)]*(1<<(m-L)); code+=1
        code<<=1
    assert len(t)==1<<m
    return t,m
def dec(br,t):
    tb,m=t; s,l=tb[br.peek(m)]; br.drop(l); return s
def readlens(br,lens,a,b):
    pt=table([br.get(4) for _ in range(20)]); i=a
    while i<b:
        z=dec(br,pt)
        if z==17 or z==18:
            run=br.get(4)+4 if z==17 else br.get(5)+20
            lens[i:i+run]=[0]*run; i+=run
        elif z==19:
            run=br.get(1)+4; v=(lens[i]-dec(br,pt))%17
            lens[i:i+run]=[v]*run; i+=run
        else: lens[i]=(lens[i]-z)%17; i+=1
    assert i==b
def decompress(data,usize):
    # tira os cabeçalhos de quadro do XMemCompress
    s=bytearray(); p=0; got=0
    while got<usize:
        if data[p]==0xFF: u,c=struct.unpack_from('>HH',data,p+1); p+=5
        else: u,c=32768,struct.unpack_from('>H',data,p)[0]; p+=2
        s+=data[p:p+c]; p+=c; got+=u
    br=Bits(bytes(s)); out=bytearray()
    if br.get(1): br.get(32)
    R=[1,1,1]; main=[0]*528; length=[0]*249; left=0; btype=0; boundary=32768; odd=0
    while len(out)<usize:
        if left==0:
            if btype==3 and odd: br.p+=1
            btype=br.get(3); left=(br.get(16)<<8)|br.get(8); odd=left&1
            if btype==3:
                if br.n%16==0: br.fill(16)
                br.align(); br.p-=br.n//8; br.n=0; br.b=0
                R=list(struct.unpack_from('<3I',br.d,br.p)); br.p+=12
            else:
                assert btype in(1,2), btype
                if btype==2: al=table([br.get(3) for _ in range(8)])
                readlens(br,main,0,256); readlens(br,main,256,528); mt=table(main)
                readlens(br,length,0,249); lt=table(length)
        run=min(left,boundary-len(out),usize-len(out))
        end=len(out)+run
        if btype==3:
            out+=br.d[br.p:br.p+run]; br.p+=run
        else:
            while len(out)<end:
                sym=dec(br,mt)
                if sym<256: out.append(sym); continue
                sym-=256; n=sym&7; slot=sym>>3
                if n==7: n+=dec(br,lt)
                n+=2
                if slot==0: off=R[0]
                elif slot<3: off=R[slot]; R[slot]=R[0]; R[0]=off
                else:
                    e=EXTRA[slot]; off=BASE[slot]-2
                    if btype==2 and e>=3: off+=br.get(e-3)<<3; off+=dec(br,al)
                    else: off+=br.get(e)
                    R=[off,R[0],R[1]]
                assert 0<off<=len(out), 'offset'
                for _ in range(n): out.append(out[-off])
            assert len(out)==end, 'overrun'
        left-=run
        if len(out)==boundary:
            boundary+=32768
            if btype!=3 or left==0:
                if br.n%16: br.align()
    return bytes(out)
