"""Visita sites de empresas (respeitando robots.txt, sem decodificar e-mail ofuscado) e guarda e-mails publicados.
Uso: python3 coletar.py K N  (processo K de N)."""
import sys,os,json,re,threading,urllib.parse,time
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','prospeccao_juridica','coletor'))
import web
web._cache_write=lambda u,d:None; web._cache_read=lambda u:None
web.DELAY=1.5
W='/tmp/claude-0/s/950361566095/scratchpad'
k,n=int(sys.argv[1]),int(sys.argv[2])
U=json.load(open(W+'/uni.json'))
order=['ro','rh','atend','mkt','venda','saude','edu','outros','tech']
for c in U: U[c].sort(key=lambda x:-x[1])
# intercala as categorias, comecando pelas mais aderentes
weights={'ro':3,'rh':4,'atend':4,'mkt':4,'venda':3,'saude':3,'edu':2,'outros':2,'tech':2}
seq=[];pos={c:0 for c in order}
while any(pos[c]<len(U[c]) for c in order):
    for c in order:
        seq+=[(d,c) for d,_ in U[c][pos[c]:pos[c]+weights[c]*10]]; pos[c]+=weights[c]*10
seq=seq[k::n]
PAGE=re.compile(r'trabalhe|carreira|vaga|talento|curricul|faca-parte|faça parte|junte|recrut|contato|fale|equipe|quem-somos|time',re.I)
PRI=re.compile(r'trabalhe|carreira|vaga|talento|curricul|parte|junte|recrut',re.I)
PARK=re.compile(r'dom[ií]nio (est[aá] )?(registrado|[àa] venda)|domain is for sale|em constru[cç][aã]o|index of /|lorem ipsum',re.I)
REM=re.compile(r'home[ -]?office|trabalho remoto|vagas? remotas?|100% remot|atua[cç][aã]o remota',re.I)
out=open(f'{W}/res_{k}.jsonl','a'); lock=threading.Lock()
def work(it):
    d,cat=it; r={'d':d,'cat':cat,'e':[]}
    try:
        h=None
        for u in (f'https://{d}/',f'https://www.{d}/'):
            h=web.fetch(u)
            if h: break
        if h and h['html']:
            base=urllib.parse.urlsplit(h['final']).netloc.replace('www.','')
            links=[]
            for href,t in web.anchors_of(h['html']):
                x=urllib.parse.urljoin(h['final'],href.split('#')[0]); p=urllib.parse.urlsplit(x)
                if p.scheme in('http','https') and p.netloc.replace('www.','')==base and (PAGE.search(p.path) or PAGE.search(t)) and x not in links and x!=h['final']: links.append(x)
            links.sort(key=lambda u:0 if PRI.search(u) else 1)
            txt=web.text_of(h['html'])
            if not PARK.search(txt[:3000]):
                r['title']=web.title_of(h['html']); r['site']=h['final']
                got={}
                for u,pg in [(h['final'],h)]+[(u,web.fetch(u)) for u in links[:3]]:
                    if not pg or not pg['html']: continue
                    body=web.text_of(pg['html'])
                    if REM.search(body): r['remoto']=u
                    em=web.emails_in(pg['html'])[:25]
                    for e,c in web.contexts(pg['html'],em,240).items():
                        pri=bool(PRI.search(urllib.parse.urlsplit(u).path))
                        if e not in got or (pri and not got[e][2]): got[e]=(u,c,pri)
                r['e']=[(e,u,c,p) for e,(u,c,p) in got.items()]
    except Exception as ex:
        r['err']=str(ex)[:80]
    with lock:
        out.write(json.dumps(r,ensure_ascii=False)+'\n'); out.flush()
with ThreadPoolExecutor(60) as ex:
    list(ex.map(work,seq))
