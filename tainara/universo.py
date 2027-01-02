"""Dominios .br do grafo do Common Crawl cujo nome indica empresa que contrata atendimento/vendas/social."""
import requests,zlib,re,json,sys
CA='/root/.ccr/ca-bundle.crt'
CATS={'atend':r'callcenter|contactcenter|teleatend|telemarketing|televendas|atendimento|atende|bpo|contact|cobranca|helpdesk|suporte|sac(?=\.)',
 'rh':r'(^rh|rh(?=\.))|recrutamento|talentos|recursoshumanos|consultoriarh|gestaodepessoas|selecao|terceiriza',
 'mkt':r'marketing|agencia|midia|social|conteudo|publicidade',
 'venda':r'seguros|corretora|consorcio|credito|promotora|vendas|franquia',
 'saude':r'odonto|clinica|telemedicina|saude',
 'tech':r'software|sistemas|solucoes|tecnologia|tech',
 'edu':r'ead(?=\.)|cursos|educacao|ensino|faculdade',
 'outros':r'ecommerce|loja|turismo|viagens|telecom|fibra|internet|energiasolar|solar',
 'ro':r'cacoal|rondonia|jiparana|jipa|pimentabueno|rolimdemoura|vilhena|ariquemes|portovelho'}
CATS={k:re.compile(v) for k,v in CATS.items()}
BAD=re.compile(r'\.(gov|edu|org|mil|jus|leg|mp|def|mus|g12|adv)\.br$|blogspot|advoc|prefeitura|sindicato|gupy|vagas|curriculo|porn|bet(?=\.)|casino|apostas|cassino')
def run(ed):
    u=f'https://data.commoncrawl.org/projects/hyperlinkgraph/{ed}/domain/{ed}-domain-vertices.txt.gz'
    r=requests.get(u,stream=True,verify=CA,timeout=120); r.raise_for_status()
    d=zlib.decompressobj(31); buf=b''; seen=False; out={k:[] for k in CATS}
    for ch in r.iter_content(1<<20):
        data=d.decompress(ch)
        while d.eof and d.unused_data:
            rest=d.unused_data; d=zlib.decompressobj(31); data+=d.decompress(rest)
        buf+=data
        *lines,buf=buf.split(b'\n')
        if not lines: continue
        if not seen and lines[-1].split(b'\t')[1]<b'br.': continue
        for l in lines:
            p=l.decode().split('\t'); rv=p[1]
            if rv.startswith('br.'):
                seen=True
                dom='.'.join(reversed(rv.split('.')))
                if BAD.search(dom): continue
                for k,rx in CATS.items():
                    if rx.search(dom[:-3]) : out[k].append((dom,int(p[2]) if len(p)>2 else 1)); break
        if seen and lines[-1].split(b'\t')[1]>b'br~': break
    return out
o=run('cc-main-2026-jul-aug-sep')
json.dump(o,open('/tmp/claude-0/s/950361566095/scratchpad/uni.json','w'))
print({k:len(v) for k,v in o.items()})
