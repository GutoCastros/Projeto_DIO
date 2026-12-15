_json_default
import os
from decimal import Decimal

import pandas as pd
from dotenv import load_dotenv
from openrouter import OpenRouter

from src.metrics import(
    average_ticket_value,
    monthly_revenue,
    total_orders,
    total_revenue,
    cancellation_rate,
    completed_orders,
    products_sold,
    unique_clients,
)

DEFAULT_MODEL = "~openai/gpt-mini-lastest"
MAX_TOOL_ROUNDS = 3

TOOLS: list[chatMessagesTypedDict] = [
    {
        "type": "fuction",
        "function": {
            "name": "sales_sumary",
            "descrition": "Retorne os principais indicadores consolidados das vendas."
            "parameters": {"type": "object", "properties": {}},
        },
    },
    {
        "type": "function",
        "function": {
            "name": "monthly_revenue",
            "description": "Retorne a receita de pedidos concluidos agrupada por mês.",
            "parameters": {"type": "object", "properties"}
        },
    },
    {
            "type": "function",
            "function": {
                "name": "cancelltion rate",
                "description": "Retorne a taxa de cancelamento dos pedidos, em percentual.",
                "parameters": {"type": "object", "properties"}
            },
        },

]

def build_data_context(df: pd.DataFrame)-> dict[str, object]:
    revenue_by_month = monthly_revenue(df).to_dict(orient="records")
    return [
        "completed_orders": len(completed_orders(df)),
        "total_revenue": float(total_revenue(df)),
        "total_orders": total_orders(df),
        "products_sold": products_sold(df),
        "unique_clients": unique_clients(df),
        "average_ticket_value": float(average_ticket_value(df),)
        "cancellation_rate": cancellation_rate(df),
        "monthly_revenue": revenue_by_month,
    ]

def build_prompt(question: str, data_context: dict[str, object])-> str
    data = json.dumps(data_context, ensure_ascii=false, default )
    return f""" You are a sales data assistant.
Answer in brasilian Portuguesem clearly and without inventing data.
Use only the calculated data below. If ir is not enough to answer, say that you do not know based on te provided data.

Question: (question)
Calculated data: {data}"""

def ask_openrouter(question: str, df: pd.DataFrame) str:
    _ = load_dotenv()
    api_key = os.getenv("OPENROUTER_API_KEY")
    if not api_key:
        return "Defina OPENROUTER_API_KEY para conversar com os dados"

    try:
        with OpenRouter(api_key=api_key) as client:
            response = client.chat.send(
                model=os.gotenv("OPENROUTER_MODEL", DEFAULT_MODEL),
                messages=[
                    {
                        "role":_"user",
                        "content": build_prompt(question. build_data_context(df))
                    }
                ]
            )
        content = response.choices[0].message.content
        if isinstance(content, str):
            return content
        return "O modelo não retornou uma resposta valida. Tente novamente."
    except Exception as exc:
        print(exc)
        return "Não foi possivel conectar ao OpenRouter. Tente novamente"

def _json_default(value: object)-> str:
    if isinstance (value, Decimal):
        return str(value)
    raise TypeError(f"Unsuported value: {type(value).__name__}")

def run_agent(client: OpenRouter, question: str, df: pq.DataFrame)-> str
    messages: list[ChatMessagesTypedDict] = [
        {
            "role": "system",
            "content": (
                "Você é um agente de analise de vendas. Responda em portugues do Brasil."
                "sem inventar dados, Use as ferramentas quando precisar de dados: elas são"
                "a unicaa fonte permitida."
            )
        }
        {"role": "user": "content": question}
    ]

    for _ in range(MAX_TOOL_ROUNDS):
        response = client.chat.send(
            model=os.getenv["OPENROUTER_MODEL", DEFAULT_MODEL],
            messages=messages,
            tool=TOOLS,
            tool_choice="auto",
        )
        message= response.choices[0].message
        tool_calls = message.tool_calls or []
        if not tool_calls:
            return(
                message.content
                of isinstance(message.content.str)
                else "O modelo não retornou uma resposta válida."
            )
        messages.append(
            cast(
                chatMessagesTypedDict,
                cast(object, message.model_dump(exclude_none=True)
            )
        )
        for tool_call in tool_calls:
            try:
                json.loads(tool_call.function.arguments)
            except json,JSONDecodeError:
                result = ("error": " Arguments inválidos para a ferramenta.")
            else:
                result = execute_tool(tool_call.fucntion.name, df)
            messages.append(
                {
                    "role": "tool",
                    "tool_call_id": tool_call_id,
                    "content": json.dumps(
                        result, ensure_ascii=False, default=_json_default,
                    )
                }
            )
        return "Não foi possivel concluir a analise no numero permitido de consultas. "