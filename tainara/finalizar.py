"""Merge crawl results, sort by priority, output final spreadsheet."""
import json, csv, glob
W = '/tmp/claude-0/s/950361566095/scratchpad'

# Merge all rows from montar.py output (rows.json)
R = json.load(open(f'{W}/rows.json'))
print(f'Total coletado: {len(R)} e-mails únicos')

# Load vacancies
V = csv.DictReader(open('vagas_abertas.csv',encoding='utf-8-sig'),delimiter=';')
vagas = {v['empresa'].strip():v['link'] for v in V}

# Tier 1 = RH (nivel==1); Tier 2 = careers page mention (nivel==2); Tier 3 = rest
# Sort: nível, depois se menciona "remoto"
R.sort(key=lambda x:(x['nivel'], not x['menciona_remoto']))

# Output
out = csv.DictWriter(open('prospectos.csv','w',encoding='utf-8-sig'),
  fieldnames=['email','empresa','tipo','site','menciona_remoto','vaga_aberta'])
out.writeheader()
for r in R[:2000]:
    out.writerow({
        'email': r['email'],
        'empresa': r['empresa'] or r['site'][:50],
        'tipo': r['tipo'],
        'site': r['site'],
        'menciona_remoto': r['menciona_remoto'],
        'vaga_aberta': vagas.get(r['empresa'],'') or vagas.get((r['empresa'] or '').strip(),'')
    })

print(f'Planilha exportada: prospectos.csv')
print(f'Vagas abertas: {len(vagas)} encontradas, {sum(1 for r in R[:2000] if vagas.get(r["empresa"]))} casadas')

# Resumo por tipo
tipos = {}
for r in R[:2000]:
    t = r['tipo']
    tipos[t] = tipos.get(t,0) + 1
print(f'Distribuição: {tipos}')
