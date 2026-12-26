import sys,json,io
sys.stdout=io.TextIOWrapper(sys.stdout.buffer,encoding='utf-8')
m={e['id']:e for e in json.load(open('extraido/mestre.json',encoding='utf-8'))}
i=[x for x in json.load(open('texto/lotes/indice.json',encoding='utf-8')) if x['lote']==sys.argv[1]][0]
for k in i['ids']:
    e=m[k]; t=(e.get('fr') or e['en']).replace('\r\n','\\n')
    print(k+'\t'+t)
