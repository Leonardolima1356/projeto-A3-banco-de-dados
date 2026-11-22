
import streamlit as st
import pandas as pd

from database.conexao import consultar

st.set_page_config(
    page_title="Volkswagen Motors",
    page_icon="🚗",
    layout="wide"
)

st.title("🚗 Volkswagen Motors")
st.caption("Sistema de Gerenciamento da Montadora")

st.divider()

try:
    # Buscar indicadores diretamente do PostgreSQL
    _, resultado = consultar("""
        SELECT
            (SELECT COUNT(*) FROM funcionarios),
            (SELECT COUNT(*) FROM clientes),
            (SELECT COUNT(*) FROM veiculos),
            (SELECT COUNT(*) FROM vendas)
    """)

    funcionarios, clientes, veiculos, vendas = resultado[0]

    st.success("Banco de dados conectado ao PostgreSQL.")

    col1, col2, col3, col4 = st.columns(4)

    col1.metric("Funcionários", funcionarios)
    col2.metric("Clientes", clientes)
    col3.metric("Veículos", veiculos)
    col4.metric("Vendas", vendas)

    st.divider()

    st.subheader("Resumo de Estoque")

    colunas, dados = consultar("""
        SELECT
            v.modelo AS "Modelo",
            v.ano AS "Ano",
            v.cor AS "Cor",
            e.quantidade AS "Quantidade"
        FROM estoque e
        INNER JOIN veiculos v
            ON e.id_veiculo = v.id_veiculo
        ORDER BY v.modelo
    """)

    df = pd.DataFrame(dados, columns=colunas)

    st.dataframe(
        df,
        width=True,
        hide_index=True
    )

except Exception as erro:
    st.error("Erro ao carregar o dashboard.")
    st.exception(erro)

st.divider()

st.caption("Volkswagen Motors © 2026")
