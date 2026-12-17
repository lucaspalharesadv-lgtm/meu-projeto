# -*- coding: utf-8 -*-
"""Passada de equipe: para cada escritorio ja na base, le home + paginas de equipe, socios, advogados, contato,
carreiras, privacidade e imprensa, e guarda TODOS os e-mails escritos no proprio site (sem limite de 2 por escritorio).
So endereco do dominio do escritorio; nada deduzido, nada de webmail pessoal. Respeita robots.txt (web.fetch).
Uso: SHARD=k/n python3 equipe_pass.py    Saida: estado/equipe_<k>.json {dominio: [[email, tipo, contexto, pagina], ...]}"""
import sys, os, re, json, csv, urllib.parse
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import web
from concurrent.futures import ThreadPoolExecutor
HERE = os.path.dirname(os.path.abspath(__file__))
k, n = map(int, os.environ.get('SHARD', '0/1').split('/'))
OUT = os.path.join(HERE, 'estado', f'equipe_{k}.json')
KEY = re.compile(r'equipe|time|s[oó]cios?|advogad|profission|corpo|quem.?somos|sobre|institucional|contato|fale|atendimento|'
                 r'carreira|trabalhe|talento|imprensa|ouvidoria|privacidad|lgpd|lideran|diretoria|administra|areas?', re.I)
RH = re.compile(r'^(rh|vagas?|curriculos?|talentos?|recrutamento|selecao|sele[cç][aã]o|carreiras?|trabalheconosco|trabalhe|pessoas|dp|gestaodepessoas|recursoshumanos)$', re.I)
INST = re.compile(r'^(contato|contatos|atendimento|faleconosco|fale|comercial|juridico|escritorio|adm|administrativo|secretaria|recepcao|geral|info|imprensa|ouvidoria|financeiro|marketing|comunicacao|lgpd|dpo|privacidade)$', re.I)
WEB = re.compile(r'@(gmail|hotmail|outlook|yahoo|uol|bol|terra|icloud|live|msn|ig)\.', re.I)
def base(d): return re.sub(r'^www\.', '', d.lower()).split('.')[0]
sites = {}
for r in csv.DictReader(open(os.path.join(HERE, '..', 'PARCERIAS_ASSOCIADO_500.csv'), encoding='utf-8-sig')):
    u = r['Fonte (link)'].strip()
    if not u.startswith('http'): continue
    d = urllib.parse.urlsplit(u).netloc.lower().replace('www.', '')
    if d and d not in sites: sites[d] = u
doms = sorted(sites)[k::n]
done = json.load(open(OUT)) if os.path.exists(OUT) else {}
doms = [d for d in doms if d not in done]
print('dominios', len(doms), flush=True)
def tipo(e):
    loc = e.split('@')[0]
    if RH.match(loc): return 'RH'
    if INST.match(loc): return 'institucional'
    return 'nominal (equipe/socio)'
def work(d):
    home = sites[d]
    p = web.fetch(home)
    if not p: return d, None
    pages = [(home, p['html'])]
    root = urllib.parse.urlsplit(p.get('final') or home)
    seen = {home}
    for h, t in web.anchors_of(p['html']):
        if len(pages) >= 9: break
        u = urllib.parse.urljoin(p.get('final') or home, h.split('#')[0])
        if urllib.parse.urlsplit(u).netloc.replace('www.', '') != root.netloc.replace('www.', ''): continue
        if u in seen or not KEY.search(h + ' ' + (t or '')): continue
        seen.add(u)
        q = web.fetch(u)
        if q: pages.append((u, q['html']))
    out = {}
    for u, htm in pages:
        for e in web.emails_in(htm):
            if WEB.search(e): continue
            dd = e.split('@')[1]
            if base(dd) != base(d) and base(dd) not in base(d) and base(d) not in base(dd): continue
            if e in out: continue
            ctx = ''
            try: ctx = re.sub(r'\s+', ' ', (web.contexts(htm, [e], 200) or {}).get(e, '') if isinstance(web.contexts(htm, [e], 200), dict) else '')[:170]
            except Exception: pass
            out[e] = [e, tipo(e), ctx, u]
    return d, list(out.values())
cnt = 0
with ThreadPoolExecutor(16) as ex:
    for d, r in ex.map(work, doms):
        done[d] = r if r is not None else []
        cnt += 1
        if cnt % 50 == 0:
            json.dump(done, open(OUT, 'w'), ensure_ascii=False)
            print(cnt, 'visitados |', sum(len(v) for v in done.values()), 'e-mails', flush=True)
json.dump(done, open(OUT, 'w'), ensure_ascii=False)
print('FIM', cnt, sum(len(v) for v in done.values()), flush=True)
