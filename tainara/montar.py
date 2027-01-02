"""Classifica os e-mails coletados. Uso: python3 montar.py [--mx]"""
import json,re,glob,sys,os,csv,collections
W='/tmp/claude-0/s/950361566095/scratchpad'
HR=re.compile(r'^(rh|r\.h|recrutamento|recruta|curriculo|curriculos|curriculum|cv|vagas?|talentos?|selecao|gente|gentegestao|pessoas|trabalheconosco|trabalhe|carreiras?|dp|departamentopessoal|hr|people|jobs|recursoshumanos|oportunidades?|genteegestao)([._\-\d]|@|rh)',re.I)
NO=re.compile(r'^(dpo|lgpd|privacidade|privacy|noreply|no-reply|nao-?responda|compras|imprensa|denuncia|etica|ouvidoria|fiscal|nfe|xml|boleto|postmaster|abuse|webmaster|juridico|seu|nome|email|usuario|exemplo|teste)',re.I)
GEN=re.compile(r'^(contato|contact|faleconosco|fale|comercial|atendimento|adm|administrativo|administracao|gerencia|diretoria|relacionamento|vendas|sac|suporte|info|ola|oi)',re.I)
CTXHR=re.compile(r'curr[ií]cul|recursos humanos|\bRH\b|trabalhe conosco|vagas|recrutamento',re.I)
LEAD=re.compile(r'\b(gerente|head|coordenador[a]?|diretor[a]?|supervisor[a]?|CEO|s[oó]ci[oa])\b',re.I)
LAW=re.compile(r'advoga|advocacia',re.I)
FREE=re.compile(r'@(gmail|hotmail|outlook|yahoo|uol|bol|terra|live|icloud)\.',re.I)
rows=[];seen=set();nsite=0
for f in glob.glob(W+'/res_*.jsonl'):
    for l in open(f):
        try: r=json.loads(l)
        except Exception: continue
        nsite+=1
        if not r.get('site') or LAW.search(r.get('title','')): continue
        cand=[]
        for e,u,c,p in r['e']:
            if NO.match(e) or e in seen or e.endswith('.gov.br'): continue
            dom=e.split('@')[1]
            own=dom.split('.')[0]==r['d'].split('.')[0]
            if HR.match(e): t=(1,'RH')
            elif p and CTXHR.search(c): t=(2,'Currículo (página de vagas)')
            elif LEAD.search(c) and not GEN.match(e) and own: t=(3,'Gestor/responsável publicado no site')
            elif GEN.match(e) and (own or FREE.search(e)): t=(4,'Contato geral da empresa')
            else: continue
            if not own and not FREE.search(e) and t[0]>1: continue
            cand.append((t,e,u,c))
        cand.sort(key=lambda x:(x[0][0],x[1].split('@')[0] not in('contato','rh')))
        keep=[];n=collections.Counter()
        for t,e,u,c in cand:
            lim={1:3,2:2,3:3,4:1}[t[0]]
            if n[t[0]]>=lim or (t[0]==4 and keep): continue
            n[t[0]]+=1;keep.append((t,e,u,c))
        for t,e,u,c in keep:
            seen.add(e)
            rows.append({'nivel':t[0],'tipo':t[1],'email':e,'empresa':r['title'][:100],'area':r['cat'],'site':r['site'],'menciona_remoto':'sim' if r.get('remoto') else '','fonte':u})
print('sites',nsite,'linhas',len(rows),dict(collections.Counter(x['nivel'] for x in rows)),'remoto',sum(bool(x['menciona_remoto']) for x in rows))
if '--save' in sys.argv: json.dump(rows,open(W+'/rows.json','w'),ensure_ascii=False)
