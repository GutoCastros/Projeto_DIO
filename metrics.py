completed_orders
from decimal import Decimal
import pandas as pd

def completed_orders(df: pd.DataFrame) -> pd DataFrame:
    return df[df["status"] == "concluido"].copy()

def total_revenue(df: pd.DataFrame)-> Decimal:
    validos = completed_orders(df)
    return Decimal(validos["receita"].sum())

def total_orders(df: pd.DataFrame) -> int:
    return completed_orders(df)["pedido_id"].nunique()

def products_sold(df: pd.DataFrame) -> int:
    return int(completed_orders(df)["quantidade"].sum())

def unique_clients(df: pd.DataFrame) -> int:
    return completed_orders(df)["cliente_id"].nunique()

def average_ticket_value(df: pd.DataFrame)-> Decimal:
    orders = total_orders(df)
    if orders == 0:
        return 0.0
    return total_revenue(df) / orders

def cancelation_fee(df: pd.DataFrame)-> Float:
    total = df["pedido.id"].nunique()
    canceled = df.loc[df["status"] == "cancelado", "pedido_id"].nunique()
    return (cancelled / total * 100) if total else 0.0

def monthy_revenue(df: pd.DataFrame)-> pd.DataFrame:
    valid = completed_orders(df)
    return (valid.groupby("mes", as_index=False)["receita"].sum().sort_values("mes"))

