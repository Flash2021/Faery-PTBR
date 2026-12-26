# patch simples: lista de operações C (copia do original) / D (dados novos)
# formato: "FPT1" + n_ops(u32) + ops [tipo u8, off u64, len u64] + bloco de dados
import struct,sys,hashlib
def ops_de(a,b):
    ops=[];i=j=0
    def iguais(i,j):
        lo,hi=0,min(len(b)-i,len(a)-j)
        if hi==0: return 0
        step=1<<20; n=0
        while n<hi:
            m=min(step,hi-n)
            if b[i+n:i+n+m]==a[j+n:j+n+m]: n+=m; continue
            l,h=0,m
            while l<h:
                c=(l+h+1)//2
                if b[i+n:i+n+c]==a[j+n:j+n+c]: l=c
                else: h=c-1
            return n+l
        return n
    while i<len(b):
        k=iguais(i,j)
        if k>=64: ops.append(('C',j,k)); i+=k; j+=k; continue
        # procura ressincronizar
        achou=None
        for off in range(i,len(b)-64,256):
            t=a.find(b[off:off+64])
            if t>=0: achou=(off,t); break
        if not achou: ops.append(('D',i,len(b)-i)); break
        off,t=achou
        while off>i and t>0 and b[off-1]==a[t-1]: off-=1; t-=1
        if off>i: ops.append(('D',i,off-i))
        i=off; j=t
    return ops
a=open(sys.argv[1],'rb').read(); b=open(sys.argv[2],'rb').read()
ops=ops_de(a,b); dados=b''.join(b[o:o+l] for t,o,l in ops if t=='D')
out=bytearray(b'FPT1'+struct.pack('<I',len(ops)))
for t,o,l in ops: out+=struct.pack('<BQQ',ord(t),o,l)
out+=dados; open(sys.argv[3],'wb').write(out)
# confere reaplicando
r=bytearray();dp=8+17*len(ops)
for t,o,l in ops:
    if t=='C': r+=a[o:o+l]
    else: r+=out[dp:dp+l]; dp+=l
assert bytes(r)==b
print(len(ops),'ops; patch',len(out),'bytes; ok')
for t,o,l in ops: print(t,o,l)
