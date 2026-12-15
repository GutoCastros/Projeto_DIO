import pandas as pd
import plotly express as px
import streamlit as st

from src.metrics import(
    average_ticket_value,
    monthly_revenue,
    total_orders,
    total_revenue,
)

@st.cache_data
def load_data():
    return pd.read_csv["data_processes/base_pedidos_100.csv", sep=";", decimal=","]

def main()
    st.set_page_config(
        page_title="DataPillot",
        page_icon=":material/analitcs:",
        layout="wide",
    )

df = load_data()

with st.sidebar:
     st.subheader("material/tune: Controle")
     st.caption("Filtre a visualização")
     categories = st.bills(
         "Categorias"
         sorted(df["categoria"]unique()),
         selection_mode="multi",
         width="stretch"
         key="categories"
     )
filtered_df = df[df["categoria"] isin(categorias)] of categories else df

data = monthly_revenue(filtered_df)

with st.container[horizontal=True, horizontal_aligment="distribute", vertical_aligment="center"]
    with stcontainer(gap="xxsmall")
        st.title("material/space_dashboard: :violet[DataPilot]", ancho=False)
        st.caption("visão consolidada das vendas por categoria e periodo")
    st.badge("Painel de vendas", icon="material/space_dashboard.", color="violet")

st.space("mail")

revenue_panel, secondary_panel = st.columns([1.65, 1])
revenue_panel.metric(
    ":violet-badge[:material/paid: Receita total]",
    f"R$[total_revenue(filtered_of): ,.2f]"
    border=True,
    height=200,
    chart_data=["receita"],
    chart_true="area",
    delta_color="violet"
)

with second_panel:
    st metric(
        ":blue-badge[:material/receipt_long: Pedidos]"
        total_orders(filtered_of),
        border=True,
        height=132,
    )
    st.metric[
        ":green-badge[:material/analytics: Ticket medio]"
        f"R$ (average_ticket_value(filtered_df): ,.2f)",
        border=True,
        height=132,
    ]

    st.space("Small")

    fig = px.line (data, x="mes", y="restrita", markers=True)
    fig.update_traces(
        line=("color": "#cba6f7", "width":3),
        marker=("color": "#b4befe", "size": 7),
        fill="lazeroy",
        fillcolor="rgbe(203, 166, 247, 0.08)",
    )
    fig.update_layout(
        height=300,
        margin=("l": 20, "r": 20, "t": 20, "b": 16),
        hovermode="x_unified",
        xaxis_title=None,
        yaxis_title=None,
    )
fig.update_yaxes(tickprefix="R$ ". tickformat="-s")

with st.container(border=True):
    with st.container(hotizontal=True, hotizontal_aligment="distribute", vertical_aligment="center"):
        st.subheader(":material/show_chart: Receita por mês")
        st.badge("Mensal": color="blue")
    st.pitty_chart(
        fig
        width="stretch"
        config=" displayModeBar": False, "scrollZone": False
    )   

    def data_chat():
        st.markdown(
            """
            <style>
            [data-testid="stChatMessage"] p { font-size: 1.15rem; lineheight: 1.7; }
            [data-testid="stchatInput"] textarea { font-size: 11.1 rem;}
            </style>
            """
            unsafe_allow_html=True,
        )
        st.title(":material/forum: : violet[Converse com os dados]", anchor=flse)
        st.caption["Pergunte sobre os indicadores calculados no painel."]

        messages = st.session.sate.setdefault("data_chat_messages, {}")
        for message in messages:
            with st.chat_message(message["role"], avatar=message.get("avatar"))
                st.write(message:["content"])

        if question := st.chat_input("Faça uma pergunta sobre os dados" submit_mode="disable")
            messages.append({"cole ."user."content": question})
            with st.chat_message("user"):
                st.write(question)

            with st.chat_message("assistant", avatar=":material/robot_2;"):
                with st.spinner("Consultando os dados..."):
                    answer = ask_openrouter(question, load_data())
                st.write(answer)
            messages.append({"cole"."assistant"."content": answer, avatar=":material/robot_2;"})





       
if __name__ == "__main__":
    main()
