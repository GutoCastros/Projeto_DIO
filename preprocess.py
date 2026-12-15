import os
import pandas as pd

# ===========================================
# 1- Extração (Extract / Data Ingestion) #
# ===========================================

df = pd.read_csv("C:Projeto_Final_DIO\\base_pedidos_100.csv")

print("--- Diagnostico Inicial ---")
print(df.head())
print(df.shape)
print(df.dtypes)
print("-" * 30)

# ============================================
# 2- Transformação (Transform / Data Prep)
# ============================================

# O argumento erros="cerce" transforma datas invalidas em nulo (NaT)
df['data'] = pd.to_datetime(df['data'], errors='coerce')

#Criação de feature (variavel): extrai o periodo de ano-mês (ex: 2026-07)
df['mes']= df['data'].dt.to_period('M').astype(str)

# Padronização do texto: remove espaçoes em branco extras e padronica as minuscuças
df['status'] = df['status'].str.strip().str.lower()

# Limpeza de dados: remove linhas identicas duplicadas
df = df.drop_duplicates()

# Engenharia de atributos: calcula o faturamento total por linha de venda
df['receita'] = df['quantidade'] * df['preco_unitario']

# ============================================
# 3- carregamento (load / Data Export)
# ============================================

# Cria a pasta saida caso ela não exista
os.makedirs("data_processed", exist_ok =True)

# Salve o Dataframe limpo em um novo arquivo. CSV
# index=false evita que o pandas crie uma coluna extra de numero sem nome
df.to_csv("data_processed/Sales>clean.csv", index=false, decimal=",", sep=";")
print("\n[Sucesso] O dado limpo foi salvo em 'data_processed/sales_clean.csv'")




# st.title('DataPilot')

# col1, col2, col3 = st.columns(3)
# col1.metric('receita_total', f 'R$ {receita_total(df):,.2f}')
# col2.metric('Pedidos', total_pedidos(df))
# col3.metric('ticket_medio', f'R${ticket_medio(df):,.2f}')

# import plotly.express as px

# dados = receita_por_mes(df)
# fig = px.line(
#     dados, x='mes', y='receita', markers=True,
#     title='Receita por mes'
# )
# st.ploty_chart(fig, use_container_width=True)

# categorias = st.sidebar.multiselect(
#     'Categorias', sorted(df['categoria'].unique())
# )

# df_filtrado = df.copy()
# if categorias:
#     df_filtrado = df[df['categoria'].isin(categorias)]
