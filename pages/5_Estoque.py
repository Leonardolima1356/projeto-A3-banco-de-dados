
import streamlit as st
import pandas as pd

from database.conexao import consultar, executar

st.set_page_config(
    page_title="Estoque | Volkswagen Motors",
    page_icon="📦",
    layout="wide"
)

st.title("📦 Gerenciamento de Estoque")
st.caption("Controle de entrada e saída de veículos.")

st.divider()


# ==========================================
# CONSULTA DE ESTOQUE
# ==========================================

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
        use_container_width=True,
        hide_index=True
    )

    total_veiculos = int(df["Quantidade"].sum()) if not df.empty else 0

    modelos = len(df)

    estoque_baixo = len(
        df[df["Quantidade"] <= 5]
    ) if not df.empty else 0

    col1, col2, col3 = st.columns(3)

    col1.metric("Modelos cadastrados", modelos)
    col2.metric("Veículos disponíveis", total_veiculos)
    col3.metric("Estoque baixo", estoque_baixo)

except Exception as erro:
    st.error(f"Erro ao consultar estoque: {erro}")


st.divider()


# ==========================================
# ENTRADA DE VEÍCULOS
# ==========================================

st.subheader("Entrada de veículos")

_, veiculos = consultar("""
    SELECT id_veiculo, modelo
    FROM veiculos
    ORDER BY modelo
""")

if veiculos:

    opcoes = {
        f"{modelo} (ID: {id})": id
        for id, modelo in veiculos
    }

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

        entrada = st.form_submit_button(
            "Registrar entrada",
            use_container_width=True
        )

        if entrada:

            try:

                executar("""
                    UPDATE estoque
                    SET quantidade = quantidade + %s,
                        ultima_atualizacao = CURRENT_TIMESTAMP
                    WHERE id_veiculo = %s
                """, (
                    quantidade,
                    opcoes[veiculo]
                ))

                st.success("Entrada registrada com sucesso!")
                st.rerun()

            except Exception as erro:
                st.error(f"Erro ao registrar entrada: {erro}")

else:
    st.info("Cadastre veículos antes de movimentar o estoque.")


st.divider()


# ==========================================
# SAÍDA DE VEÍCULOS
# ==========================================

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

        saida = st.form_submit_button(
            "Registrar saída",
            use_container_width=True
        )

        if saida:

            try:

                _, resultado = consultar("""
                    UPDATE estoque
                    SET quantidade = quantidade - %s,
                        ultima_atualizacao = CURRENT_TIMESTAMP
                    WHERE id_veiculo = %s
                      AND quantidade >= %s
                    RETURNING quantidade
                """, (
                    quantidade_saida,
                    opcoes[veiculo_saida],
                    quantidade_saida
                ))

                if resultado:
                    st.success("Saída registrada com sucesso!")
                    st.rerun()

                else:
                    st.error(
                        "Estoque insuficiente para essa operação."
                    )

            except Exception as erro:
                st.error(f"Erro ao registrar saída: {erro}")


st.divider()


# ==========================================
# ALERTA DE ESTOQUE BAIXO
# ==========================================

st.subheader("⚠️ Alertas de estoque")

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
            use_container_width=True,
            hide_index=True
        )

    else:
        st.success("Todos os modelos possuem estoque acima do limite.")

except Exception as erro:
    st.error(f"Erro ao consultar alertas: {erro}")
