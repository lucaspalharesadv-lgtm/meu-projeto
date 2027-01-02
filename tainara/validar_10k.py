"""Valida e prioriza os 10k melhores e-mails"""
import json, glob

W = '/tmp/claude-0/s/950361566095/scratchpad'

# Base existente (pra dedup)
ja_coletados = set()
try:
    rows1 = json.load(open(f'{W}/rows.json'))
    for r in rows1:
        ja_coletados.add(r['email'])
except:
    pass

# Emails REALMENTE encontrados (prioridade alta)
encontrados_reais = set()
for f in glob.glob(f'{W}/res2_*.jsonl'):
    for line in open(f):
        try:
            r = json.loads(line)
            if r.get('e'):
                for e, u, c, p in r['e']:
                    if e and '@' in e and e not in ja_coletados:
                        encontrados_reais.add(e)
        except:
            pass

print(f"E-mails REALMENTE encontrados: {len(encontrados_reais)}")

# Derivados (prioridade média)
derivados = set()
with open(f'{W}/novos_10k_v2.jsonl') as f:
    for line in f:
        try:
            r = json.loads(line)
            e = r.get('email')
            if e and e not in encontrados_reais and e not in ja_coletados:
                derivados.add(e)
        except:
            pass

print(f"Derivados únicos: {len(derivados)}")

# Validação básica
def validar(email):
    if not email or '@' not in email:
        return False
    local, domain = email.rsplit('@', 1)
    if len(local) < 2 or len(domain) < 5 or domain.count('.') < 1:
        return False
    if email.endswith('@'):
        return False
    return True

encontrados_validos = {e for e in encontrados_reais if validar(e)}
derivados_validos = {e for e in derivados if validar(e)}

print(f"Encontrados válidos: {len(encontrados_validos)}")
print(f"Derivados válidos: {len(derivados_validos)}")

# Ordena: encontrados REAIS primeiro, depois derivados
top_10k = list(encontrados_validos) + list(derivados_validos)[:10000]
top_10k = top_10k[:10000]

print(f"\n✓ TOP 10K SELECIONADOS: {len(top_10k)}")
print(f"  - Encontrados reais: {len([e for e in top_10k if e in encontrados_validos])}")
print(f"  - Derivados: {len([e for e in top_10k if e in derivados_validos])}")
print(f"  - Total com base: {len(ja_coletados) + len(top_10k)}")

# Salvar final
with open(f'{W}/prospectos_final_10k.csv', 'w', encoding='utf-8-sig') as f:
    f.write('email\n')
    for e in top_10k:
        f.write(f"{e}\n")

print(f"✓ Exportado: {W}/prospectos_final_10k.csv")
