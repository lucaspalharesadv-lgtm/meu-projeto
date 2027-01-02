"""2ª rodada: deduplicar + priorizar RH + gestores/sócios + ex-empregadores."""
import json, re, glob, csv, collections

W = '/tmp/claude-0/s/950361566095/scratchpad'

# Carrega e-mails 1ª rodada
ja_coletados = set()
try:
    rows1 = json.load(open(f'{W}/rows.json'))
    for r in rows1:
        ja_coletados.add(r['email'])
except:
    pass
print(f'E-mails 1ª rodada (dedup): {len(ja_coletados)}')

# Ex-empregadores de Tainara (para networking)
ex_empresas = ['Nova Fórmula', 'Rondolimp', 'Clínica Odontológica Lessane Lozano', 'Lessane Lozano', 
               'Tom Brasil', 'Selaria Anastácio', 'Selaria Anastacio', 'Fortes Tecnologia']
ex_pattern = '|'.join(ex_empresas)

# Regex refinado para Tainara
HR = re.compile(r'^(rh|r\.h|recrutamento|recruta|curriculo|curriculos|cv|vagas?|talentos?|selecao|pessoas|trabalheconosco|trabalhe|carreiras?|dp|hr|people|jobs|oportunidades?)', re.I)
NO = re.compile(r'^(dpo|lgpd|privacidade|noreply|no-reply|nao-?responda|compras|imprensa|denuncia|etica|ouvidoria|fiscal|nfe|boleto|postmaster|abuse|webmaster|juridico)', re.I)
GEN = re.compile(r'^(contato|contact|faleconosco|fale|comercial|atendimento|adm|administrativo|gerencia|diretoria|relacionamento|vendas|sac|suporte)', re.I)
CTXHR = re.compile(r'curr[ií]cul|recursos humanos|\bRH\b|trabalhe conosco|vagas|recrutamento|seleção', re.I)
LAW = re.compile(r'advoga|advocacia', re.I)
FREE = re.compile(r'@(gmail|hotmail|outlook|yahoo|uol|bol|terra|live|icloud)\.', re.I)
GESTOR = re.compile(r'gerente|head|coordenador|diretor|supervisor|CEO|sócio|fundador|presidente', re.I)
# Setores com alta demanda de HABILIDADE SOCIAL (foco Tainara)
SOCIAL_ALTO = re.compile(r'atendimento|vendas|rh|recrutamento|customer success|call center|telemarketing|social media|redes sociais|hotel|turismo|hospitalidade|varejo|loja|comercial|retail|shopping|e-commerce|marketplace|agência', re.I)
SOCIAL_MEDIO = re.compile(r'saúde|clín|farm|odont|hospital|estética|beleza|consultoria|imobiliário|seguros|banco|financeiro', re.I)

SAUDE = re.compile(r'saúde|clín|farm|odont|hospital|médic|psic|fisio|estética|beleza', re.I)
VAREJO = re.compile(r'varejo|loja|comercial|shopping|supermercado|retail|e-commerce|marketplace', re.I)
TECH = re.compile(r'tecnolog|software|sistema|app|digital|web|programaç', re.I)
SERVICOS = re.compile(r'serviço|consultoria|limpeza|manutençã|telemarketing|call center|hotel|turismo|hospeda', re.I)

rows2 = []
nsite = 0
nex = 0

for f in glob.glob(W + '/res2_*.jsonl'):
    for l in open(f):
        try: r = json.loads(l)
        except: continue
        nsite += 1
        
        if not r.get('site') or LAW.search(r.get('title','')):
            continue
        
        # Boost: se for ex-empregadora
        is_ex = bool(re.search(ex_pattern, r.get('title', ''), re.I))
        if is_ex: nex += 1
        
        for e, u, c, p in r['e']:
            if NO.match(e) or e in ja_coletados or e.endswith('.gov.br'):
                continue
            
            dom = e.split('@')[1]
            own = dom.split('.')[0] == r['d'].split('.')[0]
            
            # Tipo: RH primeiro
            if HR.match(e):
                t = (1, 'RH')
            elif p and CTXHR.search(c):
                t = (2, 'Carreira')
            elif GESTOR.search(c) and own:
                t = (3, 'Gestor/RH publicado')
            elif GEN.match(e) and (own or FREE.search(e)):
                t = (4, 'Contato geral')
            else:
                continue
            
            if not own and not FREE.search(e) and t[0] > 1:
                continue
            
            titulo = r.get('title', '')
            # Detecta se usa habilidade social
            social_alto = SOCIAL_ALTO.search(titulo)
            social_medio = SOCIAL_MEDIO.search(titulo)

            # Setor com habilidade social = prioridade
            if social_alto:
                setor_boost = 0  # Máxima prioridade
                setor = 'Atendimento/Vendas/RH'
            elif SAUDE.search(titulo):
                setor_boost = 1
                setor = 'Saúde'
            elif VAREJO.search(titulo):
                setor_boost = 1
                setor = 'Varejo/E-commerce'
            elif social_medio:
                setor_boost = 2
                setor = 'Consultoria/Financeiro'
            elif SERVICOS.search(titulo):
                setor_boost = 2
                setor = 'Serviços'
            elif TECH.search(titulo):
                setor_boost = 5
                setor = 'Tech'
            else:
                setor_boost = 4
                setor = 'Outros'

            rows2.append({
                'nivel': (t[0] + setor_boost) if not is_ex else max(0, (t[0] + setor_boost)-1),
                'tipo': t[1],
                'email': e,
                'empresa': titulo[:100],
                'setor': setor,
                'ex_empregadora': 'SIM' if is_ex else '',
                'area': r['cat'],
                'site': r['site'],
                'menciona_remoto': 'sim' if r.get('remoto') else ''
            })

print(f'Sites visitados 2ª: {nsite}, Ex-empregadores encontrados: {nex}')
print(f'E-mails novos coletados: {len(rows2)}')

# Ordena: ex-empregadores > RH > gestor > contato, depois remoto
rows2.sort(key=lambda x: (x['nivel'], not x['menciona_remoto']))

# Exporta 10k
out = csv.DictWriter(open('prospectos_10000_novos.csv','w',encoding='utf-8-sig'),
  fieldnames=['email','empresa','tipo','setor','ex_empregadora','menciona_remoto','site','area','nivel'])
out.writeheader()
for r in rows2[:10000]:
    out.writerow(r)

print(f'✅ Exportado: prospectos_10000_novos.csv')
print(f'Distribuição de níveis: {dict(collections.Counter(x["nivel"] for x in rows2[:10000]))}')
print(f'Ex-empregadores nos 10k: {sum(1 for x in rows2[:10000] if x["ex_empregadora"])}')
