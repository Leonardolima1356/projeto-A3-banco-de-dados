import streamlit as st
import pandas as pd

from database.conexao import consultar, conectar


st.set_page_config(
    page_title="Estoque | Aurora Motors",
    page_icon="📦",
    layout="wide"
)

st.title("Estoque")


# consultar estoque atual
st.subheader("Estoque atual")


def listar_estoque():
    colunas, dados = consultar("""
        SELECT
            e.id_estoque AS "ID",
            v.modelo AS "Modelo",
            v.ano AS "Ano",
            v.cor AS "Cor",
            e.quantidade AS "Quantidade",
            v.preco AS "Preço unitário"
        FROM estoque e
        INNER JOIN veiculos v
            ON e.id_veiculo = v.id_veiculo
        ORDER BY v.modelo
    """)

    return pd.DataFrame(dados, columns=colunas)


try:
    df = listar_estoque()

    st.dataframe(
        df,
        width="stretch",
        hide_index=True
    )

    total_veiculos = int(df["Quantidade"].sum()) if not df.empty else 0
    modelos = len(df)

    estoque_baixo = (
        len(df[df["Quantidade"] <= 5])
        if not df.empty else 0
    )

    col1, col2, col3 = st.columns(3)

    col1.metric("Modelos cadastrados", modelos)
    col2.metric("Veículos disponíveis", total_veiculos)
    col3.metric("Estoque baixo", estoque_baixo)

except Exception as erro:
    st.error(f"Erro ao consultar estoque: {erro}")


# buscar veículos disponíveis para movimentação
veiculos = []
opcoes = {}

try:
    _, veiculos = consultar("""
        SELECT id_veiculo, modelo
        FROM veiculos
        ORDER BY modelo
    """)

    opcoes = {
        f"{modelo} (ID: {id_})": id_
        for id_, modelo in veiculos
    }

except Exception as erro:
    st.error(f"Erro ao carregar veículos: {erro}")


# registrar entrada de veículos
st.subheader("Entrada de veículos")

if veiculos:
    with st.form("form_entrada_estoque"):
        veiculo = st.selectbox(
            "Selecione o veículo",
            list(opcoes.keys())
        )

        quantidade = st.number_input(
            "Quantidade de entrada",
            min_value=1,
            value=1,
            step=1
        )

        entrada = st.form_submit_button("Registrar entrada")

    if entrada:
        try:
            with conectar() as conexao:
                with conexao.cursor() as cursor:
                    cursor.execute("""
                        CALL movimentar_estoque(
                            %s::INTEGER,
                            %s::INTEGER,
                            %s::VARCHAR
                        )
                    """, (
                        int(opcoes[veiculo]),
                        int(quantidade),
                        "Entrada"
                    ))

            st.success("Entrada registrada com sucesso!")
            st.rerun()

        except Exception as erro:
            st.error(f"Erro ao registrar entrada: {erro}")

else:
    st.info("Cadastre veículos antes de movimentar o estoque.")


# registrar saída de veículos
st.subheader("Saída de veículos")

if veiculos:
    with st.form("form_saida_estoque"):
        veiculo_saida = st.selectbox(
            "Selecione o veículo",
            list(opcoes.keys()),
            key="veiculo_saida"
        )

        quantidade_saida = st.number_input(
            "Quantidade de saída",
            min_value=1,
            value=1,
            step=1
        )

        saida = st.form_submit_button("Registrar saída")

    if saida:
        try:
            with conectar() as conexao:
                with conexao.cursor() as cursor:
                    cursor.execute("""
                        CALL movimentar_estoque(
                            %s::INTEGER,
                            %s::INTEGER,
                            %s::VARCHAR
                        )
                    """, (
                        int(opcoes[veiculo_saida]),
                        int(quantidade_saida),
                        "Saida"
                    ))

            st.success("Saída registrada com sucesso!")
            st.rerun()

        except Exception as erro:
            st.error(f"Erro ao registrar saída: {erro}")

# consultar alertas de estoque baixo
st.subheader("Alertas de estoque")

try:
    _, alertas = consultar("""
        SELECT
            v.modelo,
            e.quantidade
        FROM estoque e
        INNER JOIN veiculos v
            ON e.id_veiculo = v.id_veiculo
        WHERE e.quantidade <= 5
        ORDER BY e.quantidade
    """)

    if alertas:
        df_alertas = pd.DataFrame(
            alertas,
            columns=["Modelo", "Quantidade disponível"]
        )

        st.warning("Existem veículos com estoque baixo.")

        st.dataframe(
            df_alertas,
            width="stretch",
            hide_index=True
        )
    else:
        st.success("Todos os modelos possuem estoque acima do limite.")

except Exception as erro:
    st.error(f"Erro ao consultar alertas: {erro}")


st.caption("Aurora Motors © 2026")