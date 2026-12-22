# 📊 DataPilot — Painel de Vendas & Agente Conversacional com IA

O **DataPilot** é uma aplicação de análise de vendas construída em **Python** com **Streamlit**, **Plotly** e **OpenRouter**, estruturada em camadas (**ETL → Métricas → Dashboard → Agente de IA com Tool Calling**).

A arquitetura segue uma regra central de confiabilidade: **o Python calcula todas as métricas e a IA apenas interpreta e explica os resultados**, evitando alucinações numéricas mesmo utilizando modelos gratuitos (`openrouter/free`).

## 🎯 Funcionalidades

A aplicação conta com dois menus integrados via navegação lateral:

1. **Painel de Vendas (`Painel de vendas`)**

   * KPIs consolidados: **Receita Total** (com tendência em área), **Pedidos Concluídos**, **Ticket Médio**, **Receita Média por Cliente**, **Clientes Únicos** e **Taxa de Cancelamento**.

   * Filtro interativo por **categoria** (`st.pills`).

   * Gráfico de linha/área de **Receita por Mês** (Plotly).

   * Gráfico de barras horizontal de **Top 5 Cidades que Mais Vendem** (Plotly).

   * Gráfico de barras horizontal de **Receita por Categoria** (Plotly).

2. **Chat Analítico (`Converse com os dados`)**

   * Interface conversacional em português integrada ao **OpenRouter** (`openrouter/free`).

   * O agente escolhe autonomamente qual ferramenta Python acionar para responder às perguntas de negócio com base nos números exatos da base.

## ✨ Melhorias Implementadas

Além das camadas base do desafio, o projeto contempla todas as evoluções integradas entre backend, visualização e agente de IA:

* **Nova Métrica:** cálculo de **Receita Média por Cliente** (`average_revenue_per_client`), exibida no dashboard e disponível nas consultas do agente.

* **Novos Gráficos:**

  * **Top 5 Cidades que Mais Vendem** (`top_cities`) em gráfico de barras horizontal.

  * **Receita por Categoria** (`revenue_by_category`) em gráfico de barras horizontal.

* **Novas Ferramentas no Agente (incluindo parâmetros):**

  * `top_cities(limit)`: consulta o ranking das cidades líderes de faturamento.

  * `revenue_by_category`: consulta o desempenho de receita e pedidos por categoria.

  * `sales_by_period(start_month, end_month)`: permite consultar indicadores e cidades líderes filtrados por um mês específico ou intervalo (`YYYY-MM`).

* **Portfólio Documentado:** tema escuro customizado (`.streamlit/config.toml`), documentação completa e evidências de execução.

## 🤖 Ferramentas Disponíveis para o Agente de IA

O agente definido em `src/llm.py` consulta exclusivamente estas 6 ferramentas Python:

| Ferramenta | Parâmetros | Descrição | 
| ----- | ----- | ----- | 
| `sales_summary` | Nenhum | Retorna receita total, pedidos concluídos, itens vendidos, clientes únicos, ticket médio e receita média por cliente. | 
| `monthly_revenue` | Nenhum | Retorna a série mensal de receita de pedidos concluídos (`YYYY-MM`). | 
| `cancellation_rate` | Nenhum | Retorna o percentual de pedidos cancelados sobre o total de pedidos. | 
| `revenue_by_category` | Nenhum | Retorna receita e quantidade de pedidos concluídos agrupados por categoria. | 
| `top_cities` | `limit` *(opcional, padrão `5`)* | Retorna o ranking das cidades com maior receita e quantidade de pedidos concluídos. | 
| `sales_by_period` | `start_month`, `end_month` *(opcionais, formato `YYYY-MM`)* | Filtra a base pelo intervalo informado e retorna os indicadores consolidados e top cidades do período. | 

## 🗂️ Estrutura do Projeto

```
data-pilot-dio/
├── .streamlit/
│   └── config.toml          # Tema escuro customizado (paleta Catppuccin / fonte Inter)
├── assets/
│   ├── dashboard.png        # Print do painel de vendas
│   └── chat.png             # Print da conversa com o agente
├── data/
│   └── sales.csv            # Base bruta de vendas
├── data_processed/
│   └── sales_clean.csv      # Base tratada gerada pelo pipeline ETL
├── src/
│   ├── __init__.py
│   ├── preprocess.py        # Camada ETL: limpeza, padronização e engenharia de atributos
│   ├── metrics.py           # Camada de negócio: funções puras de cálculo de KPIs
│   ├── llm.py               # Camada de IA: agente com tool calling via OpenRouter
│   └── app.py               # Camada de apresentação: dashboard e chat no Streamlit
├── .env.example             # Modelo de variáveis de ambiente
├── .gitignore               # Ignora .env, .venv e arquivos temporários
├── main.py                  # Ponto de entrada da aplicação
├── pyproject.toml           # Dependências e metadados do projeto (uv)
└── README.md

```

## 📊 Origem e Tratamento dos Dados

A aplicação parte da planilha bruta `data/sales.csv`, contendo os registros de pedidos de uma loja (`pedido_id`, `data`, `produto`, `categoria`, `cliente_id`, `cidade`, `canal`, `quantidade`, `preco_unitario`, `status`).

O script `src/preprocess.py` executa o pipeline de ETL:

1. Padroniza nomes de colunas e converte o campo `data`, descartando registros com datas inválidas.

2. Cria a coluna de período mensal (`mes` no formato `YYYY-MM`).

3. Normaliza o campo `status` (remoção de espaços, acentos e caixa baixa) e higieniza colunas de texto e numéricas.

4. Remove registros duplicados e calcula a coluna `receita = quantidade * preco_unitario`.

5. Exporta a base limpa para `data_processed/sales_clean.csv` utilizando `;` como separador e `,` como separador decimal.

## 🚀 Como Executar Localmente

### Pré-requisitos

* Python 3.12+

* [uv](https://docs.astral.sh/uv/) instalado

* Conta gratuita no [OpenRouter](https://openrouter.ai/) para gerar sua API Key

### Passo a passo

1. **Clone o repositório:**

   ```
   git clone https://github.com/diegofloriano/data-pilot-dio.git
   cd data-pilot-dio
   
   ```

2. **Instale as dependências:**

   ```
   uv sync
   
   ```

3. **Configure as variáveis de ambiente:**
   Copie o arquivo `.env.example` para `.env` e adicione sua chave do OpenRouter:

   ```
   OPENROUTER_API_KEY=sk-or-v1-sua-chave-aqui
   OPENROUTER_MODEL=openrouter/free
   
   ```

4. **Execute o pré-processamento dos dados:**

   ```
   uv run python src/preprocess.py
   
   ```

5. **Inicie a aplicação Streamlit:**

   ```
   uv run streamlit run main.py
   
   ```

## 🖼️ Demonstração

### Painel de Vendas

### Converse com os Dados (Agente com Tool Calling)

## 👤 Autor

Desenvolvido por **Diego Floriano Costa** como projeto prático da **DIO (Digital Innovation One)**.
