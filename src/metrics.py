from typing import Any

import pandas as pd


def completed_orders(df: pd.DataFrame) -> pd.DataFrame:
    return df[df["status"] == "concluido"].copy()


def total_revenue(df: pd.DataFrame) -> float:
    valid = completed_orders(df)
    return round(float(valid["receita"].sum()), 2)


def total_orders(df: pd.DataFrame) -> int:
    return int(completed_orders(df)["pedido_id"].nunique())


def products_sold(df: pd.DataFrame) -> int:
    return int(completed_orders(df)["quantidade"].sum())


def unique_clients(df: pd.DataFrame) -> int:
    return int(completed_orders(df)["cliente_id"].nunique())


def average_ticket_value(df: pd.DataFrame) -> float:
    orders = total_orders(df)
    if orders == 0:
        return 0.0
    return round(total_revenue(df) / orders, 2)


def average_revenue_per_client(df: pd.DataFrame) -> float:
    clients = unique_clients(df)
    if clients == 0:
        return 0.0
    return round(total_revenue(df) / clients, 2)


def cancellation_rate(df: pd.DataFrame) -> float:
    total = int(df["pedido_id"].nunique())
    if total == 0:
        return 0.0
    cancelled = int(df.loc[df["status"] == "cancelado", "pedido_id"].nunique())
    return round((cancelled / total) * 100, 2)


def monthly_revenue(df: pd.DataFrame) -> pd.DataFrame:
    valid = completed_orders(df)
    if valid.empty:
        return pd.DataFrame(columns=["mes", "receita"])
    return (
        valid.groupby("mes", as_index=False)["receita"]
        .sum()
        .sort_values("mes")
        .assign(receita=lambda d: d["receita"].round(2))
    )


def revenue_by_category(df: pd.DataFrame) -> pd.DataFrame:
    valid = completed_orders(df)
    if valid.empty:
        return pd.DataFrame(columns=["categoria", "receita", "pedidos"])
    grouped = (
        valid.groupby("categoria", as_index=False)
        .agg(
            receita=("receita", "sum"),
            pedidos=("pedido_id", "nunique"),
        )
        .sort_values("receita", ascending=False)
    )
    grouped["receita"] = grouped["receita"].round(2)
    return grouped


def top_cities(df: pd.DataFrame, limit: int = 5) -> pd.DataFrame:
    valid = completed_orders(df)
    if valid.empty or "cidade" not in valid.columns:
        return pd.DataFrame(columns=["cidade", "receita", "pedidos"])
    grouped = (
        valid.groupby("cidade", as_index=False)
        .agg(
            receita=("receita", "sum"),
            pedidos=("pedido_id", "nunique"),
        )
        .sort_values("receita", ascending=False)
        .head(max(1, limit))
    )
    grouped["receita"] = grouped["receita"].round(2)
    return grouped


def sales_by_period(
    df: pd.DataFrame,
    start_month: str | None = None,
    end_month: str | None = None,
) -> dict[str, Any]:
    filtered = df.copy()
    if start_month:
        filtered = filtered[filtered["mes"] >= start_month]
    if end_month:
        filtered = filtered[filtered["mes"] <= end_month]

    return {
        "start_month": start_month,
        "end_month": end_month,
        "total_revenue": total_revenue(filtered),
        "total_orders": total_orders(filtered),
        "products_sold": products_sold(filtered),
        "unique_clients": unique_clients(filtered),
        "average_ticket_value": average_ticket_value(filtered),
        "average_revenue_per_client": average_revenue_per_client(filtered),
        "cancellation_rate": cancellation_rate(filtered),
        "monthly_revenue": monthly_revenue(filtered).to_dict(orient="records"),
        "top_cities": top_cities(filtered, limit=5).to_dict(orient="records"),
    }
