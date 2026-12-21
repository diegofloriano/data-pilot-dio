import os
import pandas as pd

# ETL

# 1. Extração (Extract/Data Ingestion)

df = pd.read_csv('data/sales.csv')

print("--- Diagnóstico Inicial ---")
print(df.head())
print(df.shape)
print(df.dtypes)
print("-" * 30)

# 1. Transformação (Transform/Data Prep)

# O argumento errors="coerce" transforma datas invalidas em nulo (NaT)
df['data'] = pd.to_datetime(df['data'], errors='coerce')

# Criação de feature (variável): extrai o periodo de ano-mês (ex: 2026-07)
df['mes'] = df['data'].dt.to_period('M').astype(str)

# Padronização de texto: remove espaços em branco extras e padroniza em minúsculas
df['status'] = df['status'].str.strip().str.lower()

# Limpeza de dados: remove linhas idênticas duplicadas
df = df.drop_duplicates()

# Engenharia de atributos: calcula o faturamento total por linha de venda
df['receita'] = df['quantidade'] * df['preco_unitario']

# 3. Carregamento (Load/Data Export)

# Cria a pasta de saídas caso ela não exista
os.makedirs("data_processed", exist_ok=True)

# Salva o DataFrame limpo em um novo arquivo csv
# index=False evita que o pandas crie uma coluna extra de números sem nome
df.to_csv("data_processedd/sales_clean.csv", index=False, decimal=",", sep=";")
print("\n[Sucesso] O dado limpo foi salvo em 'data_processed/sales_clean.csv'")