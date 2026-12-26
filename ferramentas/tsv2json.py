# uso: python tsv2json.py NNN < arquivo.tsv  (id<TAB>texto, \n literal vira quebra)
import sys,json,io
sys.stdin=io.TextIOWrapper(sys.stdin.buffer,encoding='utf-8')
d={}
for l in sys.stdin:
    l=l.rstrip('\r\n')
    if not l.strip() or '\t' not in l: continue
    k,v=l.split('\t',1)
    d[k]=v.replace('\\n','\n')
json.dump(d,open(f'texto/pt/{sys.argv[1]}.json','w',encoding='utf-8'),ensure_ascii=False,indent=0)
print(len(d))
