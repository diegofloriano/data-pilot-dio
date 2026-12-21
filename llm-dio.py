import json
import os
from decimal import Decimal

import pandas as pd
from dotenv import load_dotenv
from openrouter import OpenRouter

from src.metrics import (
    average_ticket_value,
    cancellation_rate,
    completed_orders,
    monthly_revenue,
    products_sold,
    total_orders,
    total_revenue,
    unique_clients,
)

DEFAULT_MODEL = "~openai/gpt-mini-latest"
MAX_TOOL_ROUNDS = 3

TOOLS: list[ChatFunctionToolFunctionTypedDict] = [
    {
        "type": "function",
        "function": {
            "name": "sales_summary",
            "description": "Retorna os principais indicadores consolidados das vendas.",
            "parameters": {"type": "object", "properties": {}},
        },
    },
    {
        "type": "function",
        "function": {
            "name": "monthly_revenue",
            "description": "Retorna a receita de pedidos concluídos agrupada por mês.",
            "parameters": {"type": "object", "properties": {}},
        },
    },
    {
        "type": "function",
        "function": {
            "name": "cancellation_rate",
            "description": "Retorna a taxa de cancelamento dos pedidos, em percentual.",
            "parameters": {"type": "object", "properties": {}},
        },
    },
]

def execute_tool(name: str, df: pd.DataFrame) -> dict[str,object]:
    tools: dict[str, Callable[[], dict[str, object]]] = {
        "sales_summary": lambda: {
            "completed_orders": len(completed_orders(df)),
            "total_revenue": float(total_revenue(df)),
            "total_orders": total_orders(df),
            "products_sold": products_sold(df),
            "unique_clients": unique_clients(df)
            "average_ticket_value": float(average_ticket_value(df)),
        },
        "monthly_revenue": lambda: {
            "monthly_revenue": monthly_revenue(df).to_dict(orient="records")
        },
        "cancellation_rate": lambda: {"cancellation_rate": cancellation_rate(df)},
    }
    tool = tools.get(name)
    return tool() if tool else ("error": f"Ferramenta desconhecida: {name}")

def run_agent(client: OpenRouter, question: str, df: pd.DataFrame) -> str:
    messages: list[ChatMessagesTypedDict] =[
        {
            "role": "system",
            "content": (
                "Você é um agente de análise de vendas. Responda em português do Brasil,"
                "sem inventar dados. Use as ferramentas quando precisar de dados; elas são"
                "a única fonte permitida."
            ),
        },
        {"role": "user", "content": question},
    ]

    for _ in range(MAX_TOOL_ROUNDS):
        response = client.chat.send(
            model=os.getenv("OPENROUTER_MODEL"),
            messages=messages,
            tools=TOOLS,
            tool_choice="auto",
        )
        message = response.choices[0].message
        tool_calls = message.tool_calls or []
        if not tool_calls:
            return (
                message.content
                if isinstance(message.content, str)
                else "O modelo não retornou uma resposta válida."
            )

        messages.append(
            cast(
                ChatMessagesTypedDict,
                cast(object, message.model_dump(exclude_none=True)),
            )
            for tool_call in tool_calls:
                try:
                    json.loads(tool_call.function.arguments)
                except json.JSONDecodeError:
                    result = ("error": "Argumentos inválidos para a ferramenta.")
                else:
                    result = execute_tool(tool_call.function.name, df)
                messages.append(
                    {
                        "role": "tool",
                        "tool_call_id": tool_call.id,
                        "content": json.dumps(
                            result, ensure_ascii=False, default=_json_default
                        ),
                    }
                )
        )
return "Não foi possível concluir a análise no número permitido de consultas."

def ask_openrouter(question: str, df: pd.DataFrame) -> str:
    _ = load_dotenv()
    api_key = os.getenv("OPENROUTER_API_KEY")
    if not api_key:
        return "Define OPENROUTER_API_KEY para conversar com os dados."
    
    try:
        with OpenRouter(api_key=api_key) as client:
            return run_agent(client, question, df)
    except Exception as exc:
        print(exc)
        return "Não foi possível conectar ao OpenRouter. Tente novamente."

def _json_default(value: object) -> str:
    if isinstance(value, Decimal):
        return str(value)
    raise TypeError(f"Unsupported value: (type(value).__name__)")

def build_data_context(df: pd.DataFrame) -> dict[str, object]:
    revenue_by_month = monthly_revenue(df).to_dict(orient="records")
    return {
        "completed_orders": len(completed_orders(df)),
        "total_revenue": float(total_revenue(df)),
        "total_orders": total_orders(df),
        "products_sold": products_sold(df),
        "unique_clients": unique_clients(df)
        "average_ticket_value": float(average_ticket_value(df)),
        "cancellation_rate": cancellation_rate(df),
        "monthly_revenue": revenue_by_month,
    }

def build_prompt(question: str, data_context: dict[str, object]) -> str:
    data = json.dumps(data_context, ensure_ascii=False, default=_json_default)
    return f"""You are a sales data assistant.


resultado = {
    'receita_total': receita_total(df_filtrado),
    'total_pedidos': total_pedidos(df_filtrado),
    'ticket_medio': ticket_medio(df_filtrado),
}

prompt = f'''Explique em português, com clareza e sem inventar dados.
Pergunta: {pergunta}
Resultado calculado: {resultado}'''

if 'mensagens' not in  st.session_state:
    st.session_state.mensagens = []

pergunta = st.chat_input('Pergunte sobre as vendas')
if pergunta:
    resposta = responder(pergunta, df_filtrado)
    st.session_state.mensagens += [
        {'role': 'user', 'content': pergunta},
        {'role': 'assistant', 'content': resposta},
    ]