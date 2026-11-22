
import streamlit as st
import pandas as pd
from database.conexao import consultar

st.set_page_config(
    page_title="Relatórios - Volkswagen Motors",
    page_icon="📊",
    layout="wide"
)

st.title("📊 Relatórios Gerenciais")
st.caption("Indicadores de desempenho da Volkswagen Motors.")
st.divider()

# Indicadores gerais
try:
    _, dados = consultar("""
        SELECT
            COALESCE(SUM(valor_total), 0),
            COUNT(*),
            COALESCE(AVG(valor_total), 0)
        FROM vendas
        WHERE status = 'Concluida'
    """)

    faturamento, total_vendas, ticket_medio = dados[0]

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Faturamento total",
        f"R$ {float(faturamento):,.2f}"
    )

    col2.metric("Vendas realizadas", total_vendas)

    col3.metric(
        "Ticket médio",
        f"R$ {float(ticket_medio):,.2f}"
    )

except Exception as erro:
    st.error("Erro ao carregar indicadores.")
    st.exception(erro)

st.divider()

# Veículos mais vendidos
st.subheader("🚗 Veículos Mais Vendidos")

try:
    colunas, dados = consultar("""
        SELECT
            ve.modelo AS "Modelo",
            SUM(iv.quantidade) AS "Unidades Vendidas",
            SUM(iv.quantidade * iv.preco_unitario) AS "Faturamento"
        FROM itens_venda iv
        INNER JOIN veiculos ve
            ON iv.id_veiculo = ve.id_veiculo
        INNER JOIN vendas v
            ON iv.id_venda = v.id_venda
        WHERE v.status = 'Concluida'
        GROUP BY ve.id_veiculo, ve.modelo
        ORDER BY SUM(iv.quantidade) DESC
    """)

    df_veiculos = pd.DataFrame(dados, columns=colunas)

    if not df_veiculos.empty:
        st.bar_chart(
            df_veiculos.set_index("Modelo")["Unidades Vendidas"]
        )

        st.dataframe(
            df_veiculos,
            use_container_width=True,
            hide_index=True
        )
    else:
        st.info("Ainda não existem vendas concluídas.")

except Exception as erro:
    st.error("Erro ao gerar relatório de veículos.")
    st.exception(erro)

st.divider()

# Vendas por funcionário
st.subheader("👥 Desempenho dos Funcionários")

try:
    colunas, dados = consultar("""
        SELECT
            f.nome AS "Funcionário",
            COUNT(v.id_venda) AS "Vendas",
            COALESCE(SUM(v.valor_total), 0) AS "Faturamento"
        FROM funcionarios f
        LEFT JOIN vendas v
            ON f.id_funcionario = v.id_funcionario
            AND v.status = 'Concluida'
        GROUP BY f.id_funcionario, f.nome
        ORDER BY COUNT(v.id_venda) DESC
    """)

    df_funcionarios = pd.DataFrame(dados, columns=colunas)

    st.dataframe(
        df_funcionarios,
        use_container_width=True,
        hide_index=True
    )

except Exception as erro:
    st.error("Erro ao gerar relatório de funcionários.")
    st.exception(erro)

st.divider()

# Estoque
st.subheader("📦 Situação do Estoque")

try:
    colunas, dados = consultar("""
        SELECT
            ve.modelo AS "Veículo",
            e.quantidade AS "Quantidade em Estoque",
            e.ultima_atualizacao AS "Última Atualização"
        FROM estoque e
        INNER JOIN veiculos ve
            ON e.id_veiculo = ve.id_veiculo
        ORDER BY e.quantidade ASC
    """)

    df_estoque = pd.DataFrame(dados, columns=colunas)

    st.dataframe(
        df_estoque,
        use_container_width=True,
        hide_index=True
    )

    if not df_estoque.empty:
        st.bar_chart(
            df_estoque.set_index("Veículo")["Quantidade em Estoque"]
        )

except Exception as erro:
    st.error("Erro ao gerar relatório de estoque.")
    st.exception(erro)

st.divider()

# Faturamento mensal
st.subheader("📅 Faturamento Mensal")

try:
    colunas, dados = consultar("""
        SELECT
            TO_CHAR(DATE_TRUNC('month', data_venda), 'MM/YYYY')
                AS "Mês",
            SUM(valor_total) AS "Faturamento"
        FROM vendas
        WHERE status = 'Concluida'
        GROUP BY DATE_TRUNC('month', data_venda)
        ORDER BY DATE_TRUNC('month', data_venda)
    """)

    df_mensal = pd.DataFrame(dados, columns=colunas)

    if not df_mensal.empty:
        st.line_chart(
            df_mensal.set_index("Mês")["Faturamento"]
        )

        st.dataframe(
            df_mensal,
            use_container_width=True,
            hide_index=True
        )
    else:
        st.info("Não existem dados de faturamento mensal.")

except Exception as erro:
    st.error("Erro ao gerar relatório mensal.")
    st.exception(erro)

st.divider()
st.caption("Volkswagen Motors © 2026")
