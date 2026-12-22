from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st

from src.llm import ask_openrouter
from src.metrics import (
    average_revenue_per_client,
    average_ticket_value,
    cancellation_rate,
    monthly_revenue,
    revenue_by_category,
    top_cities,
    total_orders,
    total_revenue,
    unique_clients,
)

PROCESSED_DATA_PATH = Path("data_processed/sales_clean.csv")


def format_brl(value: float) -> str:
    formatted = f"{value:,.2f}"
    return "R$ " + formatted.replace(",", "X").replace(".", ",").replace("X", ".")


@st.cache_data
def load_data() -> pd.DataFrame:
    if not PROCESSED_DATA_PATH.exists():
        st.error(
            "Arquivo `data_processed/sales_clean.csv` não encontrado. "
            "Execute `uv run python src/preprocess.py` antes de iniciar o painel."
        )
        st.stop()
    return pd.read_csv(PROCESSED_DATA_PATH, sep=";", decimal=",")


def sales_dashboard() -> None:
    df = load_data()
    available_categories = sorted(df["categoria"].dropna().unique().tolist())

    with st.sidebar:
        st.subheader(":material/tune: Controle")
        st.caption("Filtre a visualização")
        categories = st.pills(
            "Categorias",
            options=available_categories,
            selection_mode="multi",
        )

    filtered_df = df[df["categoria"].isin(categories)] if categories else df
    monthly_data = monthly_revenue(filtered_df)
    cities_data = top_cities(filtered_df, limit=5)
    category_data = revenue_by_category(filtered_df)

    with st.container(
        horizontal=True,
        horizontal_alignment="distribute",
        vertical_alignment="center",
    ):
        with st.container(gap="xxsmall"):
            st.title(":material/space_dashboard: :violet[DataPilot]", anchor=False)
            st.caption("Visão consolidada das vendas por categoria, cidade e período.")
        st.badge("Painel de vendas", icon=":material/space_dashboard:", color="violet")

    st.space("small")

    revenue_panel, secondary_panel = st.columns([1.65, 1])
    revenue_panel.metric(
        ":violet-badge[:material/paid: Receita total]",
        format_brl(total_revenue(filtered_df)),
        border=True,
        height=280,
        chart_data=monthly_data["receita"] if not monthly_data.empty else None,
        chart_type="area",
        delta_color="violet",
    )

    with secondary_panel:
        st.metric(
            ":blue-badge[:material/receipt_long: Pedidos concluídos]",
            total_orders(filtered_df),
            border=True,
            height=132,
        )
        st.metric(
            ":green-badge[:material/analytics: Ticket médio]",
            format_brl(average_ticket_value(filtered_df)),
            border=True,
            height=132,
        )

    st.space("small")

    extra_col1, extra_col2, extra_col3 = st.columns(3)
    extra_col1.metric(
        ":violet-badge[:material/person: Receita média / cliente]",
        format_brl(average_revenue_per_client(filtered_df)),
        border=True,
    )
    extra_col2.metric(
        ":blue-badge[:material/groups: Clientes únicos]",
        unique_clients(filtered_df),
        border=True,
    )
    extra_col3.metric(
        ":red-badge[:material/cancel: Taxa de cancelamento]",
        f"{cancellation_rate(filtered_df):.2f}%".replace(".", ","),
        border=True,
    )

    st.space("small")

    fig_monthly = px.line(monthly_data, x="mes", y="receita", markers=True)
    fig_monthly.update_traces(
        line={"color": "#cba6f7", "width": 3},
        marker={"color": "#b46efe", "size": 7},
        fill="tozeroy",
        fillcolor="rgba(203, 166, 247, 0.08)",
    )
    fig_monthly.update_layout(
        height=380,
        margin={"l": 20, "r": 20, "t": 20, "b": 16},
        hovermode="x unified",
        xaxis_title=None,
        yaxis_title=None,
    )
    fig_monthly.update_yaxes(tickprefix="R$ ", tickformat="~s")

    with st.container(border=True):
        with st.container(
            horizontal=True,
            horizontal_alignment="distribute",
            vertical_alignment="center",
        ):
            st.subheader(":material/show_chart: Receita por mês")
            st.badge("Mensal", color="blue")
        st.plotly_chart(
            fig_monthly,
            width="stretch",
            config={"displayModeBar": False, "scrollZoom": False},
        )

    st.space("small")

    cities_col, categories_col = st.columns(2)

    with cities_col:
        fig_cities = px.bar(
            cities_data.sort_values("receita", ascending=True),
            x="receita",
            y="cidade",
            orientation="h",
            text_auto=".2s",
            color_discrete_sequence=["#94e2d5"],
        )
        fig_cities.update_layout(
            height=340,
            margin={"l": 20, "r": 20, "t": 20, "b": 16},
            xaxis_title=None,
            yaxis_title=None,
        )
        fig_cities.update_xaxes(tickprefix="R$ ", tickformat="~s")

        with st.container(border=True):
            with st.container(
                horizontal=True,
                horizontal_alignment="distribute",
                vertical_alignment="center",
            ):
                st.subheader(":material/location_city: Top 5 cidades que mais vendem")
                st.badge("Ranking", color="violet")
            st.plotly_chart(
                fig_cities,
                width="stretch",
                config={"displayModeBar": False, "scrollZoom": False},
            )

    with categories_col:
        fig_category = px.bar(
            category_data.sort_values("receita", ascending=True),
            x="receita",
            y="categoria",
            orientation="h",
            text_auto=".2s",
            color_discrete_sequence=["#89b4fa"],
        )
        fig_category.update_layout(
            height=340,
            margin={"l": 20, "r": 20, "t": 20, "b": 16},
            xaxis_title=None,
            yaxis_title=None,
        )
        fig_category.update_xaxes(tickprefix="R$ ", tickformat="~s")

        with st.container(border=True):
            with st.container(
                horizontal=True,
                horizontal_alignment="distribute",
                vertical_alignment="center",
            ):
                st.subheader(":material/bar_chart: Receita por categoria")
                st.badge("Categorias", color="green")
            st.plotly_chart(
                fig_category,
                width="stretch",
                config={"displayModeBar": False, "scrollZoom": False},
            )


def data_chat() -> None:
    st.markdown(
        """
        <style>
        [data-testid="stChatMessage"] p { font-size: 1.15rem; line-height: 1.7; }
        [data-testid="stChatInput"] textarea { font-size: 1.1rem; }
        </style>
        """,
        unsafe_allow_html=True,
    )
    st.title(":material/forum: :violet[Converse com os dados]", anchor=False)
    st.caption("Pergunte sobre os indicadores calculados no painel.")

    messages = st.session_state.setdefault("data_chat_messages", [])

    with st.sidebar:
        if st.button(":material/delete_sweep: Limpar conversa", width="stretch"):
            st.session_state["data_chat_messages"] = []
            st.rerun()

    for message in messages:
        with st.chat_message(message["role"], avatar=message.get("avatar")):
            st.write(message["content"])

    if question := st.chat_input("Faça uma pergunta sobre os dados", submit_mode="disable"):
        messages.append({"role": "user", "content": question})
        with st.chat_message("user"):
            st.write(question)

        with st.chat_message("assistant", avatar=":material/robot_2:"):
            with st.spinner("Consultando os dados..."):
                answer = ask_openrouter(question, load_data())
            st.write(answer)
        messages.append(
            {"role": "assistant", "content": answer, "avatar": ":material/robot_2:"}
        )


def main() -> None:
    st.set_page_config(
        page_title="DataPilot",
        page_icon=":material/analytics:",
        layout="wide",
    )

    pages = [
        st.Page(sales_dashboard, title="Painel de vendas", icon=":material/space_dashboard:"),
        st.Page(data_chat, title="Converse com os dados", icon=":material/forum:"),
    ]
    navigation = st.navigation(pages)
    navigation.run()


if __name__ == "__main__":
    main()
