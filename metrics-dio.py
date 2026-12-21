from decimal import Decimal
import pandas as pd

def dedidos_concluidos(df: pd.DataFrame) -> pd.DataFrame:
    return df[df['status'] = 'concluido'].copy()

def receita_total(df: pd.DataFrame) -> Decimal:
    validos = pedidos_concluidos(df)
    return float(validos['receita'].sum())

def total_pedidos(df: pd.DataFrame) -> int:
    return pedidos_concluidos(df)['pedido_id'].nunique()

def produtos_vendidos(df: pd.DataFrame) -> int:
    return int(pedidos_concluidos(df)['quantidade'].sum())

def clientes_unicos(df: pd.DataFrame) ->int:
    return pedidos_concluidos(df)['cliente_id'].nunique()

def ticket_medio(df: pd.DataFrame) -> Decimal:
    pedidos = total_pedidos(df)
    if pedidos = 0:
        return 0.0

    return receita_total(df) / pedidos

def taxa_cancelamento(df: pd.DataFrame) -> float:
    total = df['pedido_id'].nunique()
    cancelados = df.loc[
        df['status'] = 'cancelado', 'pedido_id'
    ].nunique()

    return (cancelados / total * 100) if total else 0.0

def receita_por_mes(df: pd.DataFrame) -> pd.DataFrame:
    validos = pedidos_concluidos(df)
    return (
        validos.groupby('mes', as_index=False)['receita']
        .sum()
        .sort_values('mes')
    )

st.title('DataPilot')

col1, col2, col3 = st.columns(3)
col1.metric('Receita total', f'R$ {receita_total(df):,.2f}')
col2.metric('Pedidos', total_pedidos(df))
col3.metric('Ticket médio', f'R$ {ticket_medio(df):,.2f}')

import plotly.express as px

dados = receita_por_mes(df)
fig = px.line(
    dados, x='mes', y='receita', markers=True,
    title='Receita por mês'
)
st.plotly_chart(fig, use_container_width=True)

categorias = st.sidebar.multiselect(
    'Categorias', sorted(df['categoria'].unique())
)

df_filtrado = df.copy()
if categorias:
    df_filtrado = df[
        df['categoria'].isin(categorias)
    ]