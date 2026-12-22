import json
import os
from decimal import Decimal
from typing import Any

import pandas as pd
from dotenv import load_dotenv
from openrouter import OpenRouter

from src.metrics import (
    average_revenue_per_client,
    average_ticket_value,
    cancellation_rate,
    completed_orders,
    monthly_revenue,
    products_sold,
    revenue_by_category,
    sales_by_period,
    top_cities,
    total_orders,
    total_revenue,
    unique_clients,
)

DEFAULT_MODEL = "openrouter/free"
MAX_TOOL_ROUNDS = 4

SYSTEM_PROMPT = (
    "Você é o DataPilot, um agente de análise de vendas. "
    "Responda sempre em português do Brasil, de forma clara e objetiva, sem inventar números. "
    "Use obrigatoriamente as ferramentas disponíveis para obter qualquer dado ou métrica; "
    "elas são a única fonte permitida. Formate valores monetários em reais (R$)."
)

TOOLS: list[dict[str, Any]] = [
    {
        "type": "function",
        "function": {
            "name": "sales_summary",
            "description": (
                "Retorna os principais indicadores consolidados das vendas concluídas: "
                "receita total, total de pedidos, itens vendidos, clientes únicos, "
                "ticket médio e receita média por cliente."
            ),
            "parameters": {"type": "object", "properties": {}},
        },
    },
    {
        "type": "function",
        "function": {
            "name": "monthly_revenue",
            "description": "Retorna a receita de pedidos concluídos agrupada mês a mês (YYYY-MM).",
            "parameters": {"type": "object", "properties": {}},
        },
    },
    {
        "type": "function",
        "function": {
            "name": "cancellation_rate",
            "description": "Retorna a taxa de cancelamento dos pedidos em percentual (%).",
            "parameters": {"type": "object", "properties": {}},
        },
    },
    {
        "type": "function",
        "function": {
            "name": "revenue_by_category",
            "description": (
                "Retorna a receita total e a quantidade de pedidos concluídos por categoria "
                "de produto, ordenados da maior para a menor receita."
            ),
            "parameters": {"type": "object", "properties": {}},
        },
    },
    {
        "type": "function",
        "function": {
            "name": "top_cities",
            "description": (
                "Retorna o ranking das cidades que mais vendem (receita total e quantidade "
                "de pedidos concluídos), ordenado da maior para a menor receita."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "limit": {
                        "type": "integer",
                        "description": "Quantidade máxima de cidades no ranking (padrão: 5).",
                    },
                },
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "sales_by_period",
            "description": (
                "Retorna todos os indicadores de vendas e top cidades filtrados por um "
                "intervalo de meses no formato YYYY-MM. Use quando o usuário perguntar "
                "sobre um mês específico ou intervalo de datas."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "start_month": {
                        "type": "string",
                        "description": "Mês inicial no formato YYYY-MM (ex: 2025-01). Opcional.",
                    },
                    "end_month": {
                        "type": "string",
                        "description": "Mês final no formato YYYY-MM (ex: 2025-03). Opcional.",
                    },
                },
            },
        },
    },
]


def _json_default(value: object) -> str:
    if isinstance(value, Decimal):
        return str(value)
    raise TypeError(f"Unsupported value: {type(value).__name__}")


def execute_tool(name: str, arguments: dict[str, Any], df: pd.DataFrame) -> dict[str, Any]:
    if name == "sales_summary":
        return {
            "completed_order_rows": len(completed_orders(df)),
            "total_revenue": total_revenue(df),
            "total_orders": total_orders(df),
            "products_sold": products_sold(df),
            "unique_clients": unique_clients(df),
            "average_ticket_value": average_ticket_value(df),
            "average_revenue_per_client": average_revenue_per_client(df),
        }

    if name == "monthly_revenue":
        return {"monthly_revenue": monthly_revenue(df).to_dict(orient="records")}

    if name == "cancellation_rate":
        return {"cancellation_rate_percent": cancellation_rate(df)}

    if name == "revenue_by_category":
        return {"revenue_by_category": revenue_by_category(df).to_dict(orient="records")}

    if name == "top_cities":
        raw_limit = arguments.get("limit", 5)
        try:
            limit = max(1, int(raw_limit))
        except (TypeError, ValueError):
            limit = 5
        return {"top_cities": top_cities(df, limit=limit).to_dict(orient="records")}

    if name == "sales_by_period":
        return sales_by_period(
            df,
            start_month=arguments.get("start_month"),
            end_month=arguments.get("end_month"),
        )

    return {"error": f"Ferramenta desconhecida: {name}"}


def run_agent(client: OpenRouter, question: str, df: pd.DataFrame) -> str:
    model = os.getenv("OPENROUTER_MODEL") or DEFAULT_MODEL
    messages: list[dict[str, Any]] = [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": question},
    ]

    for _ in range(MAX_TOOL_ROUNDS):
        response = client.chat.send(
            model=model,
            messages=messages,
            tools=TOOLS,
            tool_choice="auto",
        )
        message = response.choices[0].message
        tool_calls = message.tool_calls or []

        if not tool_calls:
            if isinstance(message.content, str) and message.content.strip():
                return message.content
            return "O modelo não retornou uma resposta válida."

        messages.append(message.model_dump(exclude_none=True))

        for tool_call in tool_calls:
            raw_args = tool_call.function.arguments or "{}"
            try:
                parsed_args = json.loads(raw_args) if isinstance(raw_args, str) else raw_args
                if not isinstance(parsed_args, dict):
                    parsed_args = {}
            except json.JSONDecodeError:
                result: dict[str, Any] = {"error": "Argumentos inválidos para a ferramenta."}
            else:
                result = execute_tool(tool_call.function.name, parsed_args, df)

            messages.append(
                {
                    "role": "tool",
                    "tool_call_id": tool_call.id,
                    "content": json.dumps(result, ensure_ascii=False, default=_json_default),
                }
            )

    return "Não foi possível concluir a análise no número permitido de consultas."


def ask_openrouter(question: str, df: pd.DataFrame) -> str:
    load_dotenv()
    api_key = os.getenv("OPENROUTER_API_KEY")
    if not api_key:
        return "Defina OPENROUTER_API_KEY no arquivo .env para conversar com os dados."

    try:
        with OpenRouter(api_key=api_key) as client:
            return run_agent(client, question, df)
    except Exception as exc:
        print(f"[OpenRouter Error] {exc}")
        return (
            "Não foi possível obter resposta do OpenRouter agora "
            "(modelos gratuitos podem sofrer limite temporário). Tente novamente em alguns segundos."
        )
