"""Prepara planilha para envio e drafts de e-mail."""
import csv, json, os
R = json.load(open('/tmp/claude-0/s/950361566095/scratchpad/rows.json'))
V = csv.DictReader(open('vagas_abertas.csv',encoding='utf-8-sig'),delimiter=';')
vagas = {v['empresa']:v['link'] for v in V}

# Ordena: nível 1 (RH), depois localidade
R.sort(key=lambda x:(-(x['nivel']==1), x['email']))
out=csv.DictWriter(open('prospectos.csv','w',encoding='utf-8-sig'),fieldnames=['email','empresa','tipo','site','menciona_remoto','vaga_aberta'])
out.writeheader()
for r in R[:2000]:
    out.writerow({
        'email':r['email'],
        'empresa':r['empresa'] or r['site'],
        'tipo':r['tipo'],
        'site':r['site'],
        'menciona_remoto':r['menciona_remoto'],
        'vaga_aberta':vagas.get(r['empresa'],'')
    })
print(f"Planilha: {len(R[:2000])} e-mails")
print(f"Vagas abertas encontradas: {len(vagas)}")
