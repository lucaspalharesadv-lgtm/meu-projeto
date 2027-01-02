"""Vagas remotas (e em Cacoal/RO) abertas no portal publico da Gupy para o perfil."""
import requests,json,re,time,csv
S=requests.Session();S.headers['User-Agent']='Mozilla/5.0 (compatible; RadarVagas/1.0)'
T=['atendimento','atendente','teleatendimento','suporte ao cliente','sdr','pré-vendas','televendas','vendedor remoto','social media','redes sociais','secretária','assistente administrativo','customer success','relacionamento com cliente','cacoal']
J={}
for t in T:
    for p in range(1,6):
        h=S.get(f'https://portal.gupy.io/job-search/term={requests.utils.quote(t)}&page={p}',timeout=60,verify='/root/.ccr/ca-bundle.crt').text
        i=h.find('[{"id":')
        if i<0: break
        try: a,_=json.JSONDecoder().raw_decode(h[i:])
        except Exception: break
        for j in a: J[j['id']]=j
        time.sleep(1.5)
print(len(J)); print(list(next(iter(J.values())).keys()) if J else '')
json.dump(J,open('/tmp/claude-0/s/950361566095/scratchpad/gupy.json','w'))
R=[]
for j in J.values():
    n=j['name'];w=j.get('workplaceType');city=j.get('city') or ''
    if not (w=='remote' or city=='Cacoal'): continue
    if re.search(r'est[aá]gi|aprendiz|s[eê]nior|\bsr\b|especialista|analista pleno|\bpl\b|gerente|coordenador|desenvolv|engenheir|engineer|advog|PCD|defici[eê]ncia|afirmativa|pleno|head|manager|supervisor|l[ií]der',n,re.I): continue
    if not re.search(r'atend|suporte|sdr|vend|social|redes|secret|assistente|auxiliar|customer|relacionamento|consultor|recep|televend|pr[eé]-',n,re.I): continue
    if (j.get('applicationDeadline') or '9')[:10]<'2027-01-02': continue
    R.append([n,j.get('careerPageName'),'Remoto' if w=='remote' else w,city,(j.get('applicationDeadline') or '')[:10],j.get('jobUrl')])
R.sort(key=lambda x:x[0])
w=csv.writer(open('vagas_abertas.csv','w',encoding='utf-8-sig'),delimiter=';');w.writerow(['vaga','empresa','modalidade','cidade','prazo','link']);w.writerows(R)
print('vagas',len(R));print('\n'.join(f'{a} | {b}' for a,b,*_ in R[:60]))
