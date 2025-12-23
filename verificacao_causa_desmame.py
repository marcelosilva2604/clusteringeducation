import pandas as pd
import matplotlib.pyplot as plt
import os
from collections import Counter

# Criar pasta se nao existir
os.makedirs('causa_desmame', exist_ok=True)

# Carregar os dois arquivos
df_csv = pd.read_csv('Planilha_Congresso Pediatria_MODIFICADO_out.csv')
df_xlsx = pd.read_excel('Planilha_Congresso Pediatria_MODIFICADO_out.xlsx', sheet_name='Sheet1')

col = 'Qual é a causa mais frequente do desmame precoce, na sua prática clínica? (escolha até três opções)'

# Iniciar conteudo do markdown
md = []
md.append('# Analise da Coluna: Causa mais Frequente do Desmame Precoce')
md.append('Congresso de Pediatria - Dra Lelia\n')
md.append('*Pergunta de multipla escolha - cada participante podia escolher ate 3 opcoes*\n')

print('='*60)
print('VERIFICACAO DA COLUNA: Causa do Desmame Precoce')
print('='*60)

# 1. Comparacao CSV vs XLSX
print('\n=== 1. COMPARACAO CSV vs XLSX ===')
md.append('## 1. Comparacao CSV vs XLSX\n')

# Usar indice da coluna (7) pois XLSX tem nome diferente
col_idx = 7

diferencas = []
for i in range(len(df_csv)):
    csv_val = str(df_csv.iloc[i, col_idx]).strip()
    xlsx_val = str(df_xlsx.iloc[i, col_idx]).strip()
    if csv_val != xlsx_val:
        diferencas.append({'Linha': i + 1, 'CSV': csv_val, 'XLSX': xlsx_val})

print(f'Total de participantes: {len(df_csv)}')
print(f'Diferencas: {len(diferencas)}')

md.append(f'- Total de participantes: {len(df_csv)}')
md.append(f'- Diferencas encontradas: {len(diferencas)}')

if len(diferencas) == 0:
    print('CSV e XLSX BATEM 100%!')
    md.append('- **CSV e XLSX BATEM 100%!**\n')

# 2. Valores nulos
print('\n=== 2. VALORES NULOS ===')
md.append('## 2. Valores Nulos\n')

nulos = df_csv[col].isna().sum()
print(f'Nulos: {nulos}')
md.append(f'- Valores nulos: {nulos}')

if nulos == 0:
    print('NENHUM VALOR NULO!')
    md.append('- **NENHUM VALOR NULO!**\n')

# 3. Separar respostas individuais
print('\n=== 3. SEPARANDO RESPOSTAS ===')
md.append('## 3. Totais\n')

todas_causas = []
qtd_por_pessoa = []

for resp in df_csv[col].dropna():
    causas = [a.strip() for a in str(resp).split(';') if a.strip()]
    todas_causas.extend(causas)
    qtd_por_pessoa.append(len(causas))

print(f'Total de participantes: {len(df_csv)}')
print(f'Total de respostas individuais: {len(todas_causas)}')
print(f'Media de causas por pessoa: {len(todas_causas)/len(df_csv):.1f}')

md.append(f'- Total de participantes: {len(df_csv)}')
md.append(f'- Total de respostas individuais: {len(todas_causas)}')
md.append(f'- Media de causas por pessoa: {len(todas_causas)/len(df_csv):.1f}\n')

# 4. Contagem por causa
print('\n=== 4. CONTAGEM POR CAUSA ===')
md.append('## 4. Contagem por Causa\n')
md.append('*Porcentagem calculada sobre os 290 participantes*\n')

contagem = Counter(todas_causas)

md.append('| Causa | Quantidade | % dos participantes |')
md.append('|-------|------------|---------------------|')

for causa, qtd in contagem.most_common():
    pct = (qtd / len(df_csv)) * 100
    # Nome curto para impressao no terminal
    nome_curto = causa[:60] + '...' if len(causa) > 60 else causa
    print(f'{nome_curto}: {qtd} ({pct:.1f}%)')
    md.append(f'| {causa} | {qtd} | {pct:.1f}% |')

md.append('')

# 5. Quantidade de causas por pessoa
print('\n=== 5. QUANTIDADE DE CAUSAS POR PESSOA ===')
md.append('## 5. Quantidade de Causas por Pessoa\n')

qtd_counter = Counter(qtd_por_pessoa)

md.append('| Qtd de Causas | Pessoas | % |')
md.append('|---------------|---------|---|')

for qtd in sorted(qtd_counter.keys()):
    pessoas = qtd_counter[qtd]
    pct = (pessoas / len(df_csv)) * 100
    print(f'{qtd} causa(s): {pessoas} pessoas ({pct:.1f}%)')
    md.append(f'| {qtd} | {pessoas} | {pct:.1f}% |')

md.append('')

# 6. Graficos
print('\n=== 6. GERANDO GRAFICOS ===')
md.append('## 6. Graficos\n')

fig, axes = plt.subplots(1, 2, figsize=(16, 8))

# Grafico 1: Barras por causa (nomes abreviados)
cores = ['#FF6B6B', '#4ECDC4', '#45B7D1', '#96CEB4', '#FFEAA7', '#DDA0DD', '#FFB347', '#87CEEB']
causas_ordenadas = [x[0] for x in contagem.most_common()]
valores = [x[1] for x in contagem.most_common()]

# Nomes curtos para o grafico
nomes_curtos = []
for c in causas_ordenadas:
    if 'baixa produção' in c.lower():
        nomes_curtos.append('Baixa producao de leite')
    elif 'Retorno ao trabalho' in c:
        nomes_curtos.append('Retorno trabalho/estudos')
    elif 'rede de apoio' in c.lower():
        nomes_curtos.append('Falta rede de apoio')
    elif 'Técnica' in c:
        nomes_curtos.append('Tecnica/manejo AM')
    elif 'Fissuras' in c:
        nomes_curtos.append('Fissuras/complicacoes')
    elif 'Desconhecimento' in c:
        nomes_curtos.append('Mitos/desinformacao')
    elif 'estética' in c.lower():
        nomes_curtos.append('Medo alteracao estetica')
    elif 'Outros' in c:
        nomes_curtos.append('Outros')
    else:
        nomes_curtos.append(c[:20])

bars = axes[0].barh(nomes_curtos[::-1], valores[::-1], color=cores[:len(valores)][::-1], edgecolor='black')
axes[0].set_title(f'Causas do Desmame Precoce (Total respostas: {len(todas_causas)})', fontsize=14, fontweight='bold')
axes[0].set_xlabel('Quantidade de pessoas')
for bar, val in zip(bars, valores[::-1]):
    axes[0].text(val + 3, bar.get_y() + bar.get_height()/2, str(val), va='center', fontweight='bold')
axes[0].grid(axis='x', alpha=0.3)

# Grafico 2: Top 5 causas em pizza
top5_causas = contagem.most_common(5)
outros_total = sum([x[1] for x in contagem.most_common()[5:]])
labels_pizza = [nomes_curtos[i] for i in range(5)] + ['Outras causas']
valores_pizza = [x[1] for x in top5_causas] + [outros_total]
cores_pizza = cores[:5] + ['#D3D3D3']

axes[1].pie(valores_pizza, labels=labels_pizza, autopct='%1.1f%%', colors=cores_pizza, startangle=90, explode=[0.02]*6)
axes[1].set_title(f'Top 5 Causas + Outras (Total: {len(todas_causas)})', fontsize=14, fontweight='bold')

plt.tight_layout()
plt.savefig('causa_desmame/graficos_causa_desmame.png', dpi=150)
print('Grafico salvo em: causa_desmame/graficos_causa_desmame.png')

md.append('![Graficos Causa Desmame](graficos_causa_desmame.png)\n')

# Salvar arquivo markdown
with open('causa_desmame/analise_causa_desmame.md', 'w', encoding='utf-8') as f:
    f.write('\n'.join(md))

print('Relatorio salvo em: causa_desmame/analise_causa_desmame.md')
print('='*60)

plt.show()
