import json, re, glob, csv, collections, urllib.parse, sys
EDS=sys.argv[1:]
vis=set(json.load(open('estado/hosts_ja_vistos.json')))
for f in glob.glob('estado/cc7_done_*.json')+glob.glob('estado/cc_done*.json'):
    try: vis|=set(json.load(open(f)))
    except Exception: pass
vis={h.replace('www.','') for h in vis}
for r in csv.DictReader(open('../PARCERIAS_ASSOCIADO_500.csv',encoding='utf-8-sig')):
    vis.add(urllib.parse.urlsplit(r['Fonte (link)']).netloc.replace('www.','').lower())
OK=re.compile(r'\.(com|net|adv|law|legal|io|me|info|biz|org|co|site|online|digital|group|lawyer)$',re.I)
FORA=re.compile(r'wikipedia|wikimedia|facebook|instagram|youtube|twitter|google|blogspot|wordpress|medium\.com|linkedin|pinterest|reddit|scribd|academia|slideshare|issuu|archive\.org|amazon|github|jusbrasil|migalhas|conjur|escavador|jus\.com|vlex|planalto|un\.org|europa\.eu|catho|indeed|gupy|vagas|empregos|cloudflare|godaddy|wix|news|noticia|jornal|revista|globo|uol|r7|metropoles|\.(gov|edu|mil|int)\.|^gov\.|^edu\.',re.I)
tot={}
for ed in EDS:
    try:
        nome={}
        for l in open(f'ccidx/fb_vert_{ed}.tsv'):
            p=l.rstrip('\n').split('\t')
            if len(p)>=2: nome[p[0]]='.'.join(reversed(p[1].split('.')))
        por=collections.defaultdict(set)
        for l in open(f'ccidx/fb_edges_{ed}.tsv'):
            p=l.split()
            if len(p)>=2 and p[0] in nome: por[nome[p[0]]].add(p[1])
        for d,v in por.items(): tot[d]=max(tot.get(d,0),len(v))
        print(ed,len(por))
    except FileNotFoundError: print('falta',ed)
q=[(d,n) for d,n in tot.items() if OK.search(d) and not FORA.search(d) and d not in vis and 'www.'+d not in vis]
q.sort(key=lambda x:-x[1]); print('fila',len(q))
json.dump({'FC dominios fora do .br, quatro edicoes':q},open('ccidx/wg40_novos.json','w'))
