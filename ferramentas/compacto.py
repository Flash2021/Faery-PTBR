import sys,re
# mostra o lote sem EN quando há FR (economiza espaço); mantém estrutura
n=sys.argv[1]
lines=open(f'texto/lotes/{n}.txt',encoding='utf-8').read().split('\n')
out=[];i=0
while i<len(lines):
    l=lines[i]
    s=l.strip()
    if s.startswith('FR:'):
        out.append(l); i+=1
        # pular bloco EN seguinte (multi-linha até próximo marcador)
        if i<len(lines) and lines[i].strip().startswith('EN:'):
            i+=1
            while i<len(lines) and not re.match(r'\s*(\[|->|#####|FR:|EN:)',lines[i]) and lines[i].strip()!='':
                i+=1
        continue
    if s.startswith('->'): i+=1; continue
    out.append(l); i+=1
print('\n'.join(out))
