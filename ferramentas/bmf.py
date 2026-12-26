import struct,sys
def parse(d):
    i=d.find(b'BMF\x03'); p=i+4; blocks={}
    while p<len(d):
        t=d[p]; sz=struct.unpack_from('<I',d,p+1)[0]
        if t<1 or t>5: break
        blocks[t]=(p+5,sz); p+=5+sz
    return i,blocks,p
def chars(d):
    i,b,_=parse(d); o,sz=b[4]; out={}
    for k in range(sz//20):
        cid,x,y,w,h,xo,yo,xa,pg,ch=struct.unpack_from('<IHHHHhhhBB',d,o+k*20)
        out[cid]=(x,y,w,h,xo,yo,xa,pg,ch)
    return out
if __name__=='__main__':
    for fn in sys.argv[1:]:
        d=open(fn,'rb').read(); i,b,end=parse(d)
        c=chars(d)
        info=d[b[1][0]:b[1][0]+b[1][1]]; common=d[b[2][0]:b[2][0]+b[2][1]]
        print(fn,'blocks',{k:v[1] for k,v in b.items()},'end',end,'len',len(d))
        print(' size',struct.unpack_from('<h',info,0)[0],'name',info[14:].split(b'\0')[0],'common',struct.unpack_from('<HHHHH',common,0))
        s=''.join(chr(k) for k in sorted(c) if k<0x110000)
        print(' ',len(c),'chars:',s)
        print('  faltam PT:',[ch for ch in 'áàâãéêíóôõúüçÁÀÂÃÉÊÍÓÔÕÚÜÇºª«»“”' if ord(ch) not in c])
