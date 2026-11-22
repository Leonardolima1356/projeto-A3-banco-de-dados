
import streamlit as st
import pandas as pd
from datetime import date
from database.conexao import consultar, conectar

st.set_page_config(
    page_title="Produção - Volkswagen Motors",
    page_icon="🏭",
    layout="wide"
)

st.title("🏭 Gerenciamento da Produção")
st.caption("Controle das ordens de fabricação de veículos.")
st.divider()

# Indicadores
try:
    _, indicadores = consultar("""
        SELECT
            COUNT(*) FILTER (
                WHERE status = 'Em andamento'
            ),
            COUNT(*) FILTER (
                WHERE status = 'Concluida'
            ),
            COALESCE(SUM(quantidade) FILTER (
                WHERE status = 'Em andamento'
            ), 0)
        FROM producao
    """)

    andamento, concluidas, unidades = indicadores[0]

    col1, col2, col3 = st.columns(3)
    col1.metric("Em andamento", andamento)
    col2.metric("Produções concluídas", concluidas)
    col3.metric("Unidades em fabricação", unidades)

except Exception as erro:
    st.error("Erro ao carregar indicadores.")
    st.exception(erro)

st.divider()

# Histórico
st.subheader("Ordens de Produção")

try:
    colunas, dados = consultar("""
        SELECT
            p.id_producao AS "Código",
            v.modelo AS "Veículo",
            p.quantidade AS "Quantidade",
            p.data_inicio AS "Início",
            p.data_conclusao AS "Conclusão",
            p.status AS "Status"
        FROM producao p
        INNER JOIN veiculos v
            ON p.id_veiculo = v.id_veiculo
        ORDER BY p.id_producao DESC
    """)

    df = pd.DataFrame(dados, columns=colunas)
    st.dataframe(df, use_container_width=True, hide_index=True)

except Exception as erro:
    st.error("Erro ao carregar as ordens de produção.")
    st.exception(erro)

st.divider()

# Nova produção
st.subheader("Registrar Nova Produção")

try:
    _, veiculos = consultar("""
        SELECT id_veiculo, modelo
        FROM veiculos
        ORDER BY modelo
    """)

    if not veiculos:
        st.warning("Cadastre um veículo antes de iniciar uma produção.")
    else:
        mapa_veiculos = {
            f"{modelo} (Código {id_})": id_
            for id_, modelo in veiculos
        }

        with st.form("form_producao"):
            veiculo = st.selectbox(
                "Veículo",
                list(mapa_veiculos.keys())
            )

            quantidade = st.number_input(
                "Quantidade a produzir",
                min_value=1,
                value=1,
                step=1
            )

            data_inicio = st.date_input(
                "Data de início",
                value=date.today()
            )

            confirmar = st.form_submit_button(
                "Registrar produção",
                use_container_width=True
            )

        if confirmar:
            try:
                executar_sql = """
                    INSERT INTO producao (
                        id_veiculo,
                        quantidade,
                        data_inicio,
                        status
                    )
                    VALUES (%s, %s, %s, %s)
                """

                with conectar() as conexao:
                    with conexao.cursor() as cursor:
                        cursor.execute(
                            executar_sql,
                            (
                                mapa_veiculos[veiculo],
                                int(quantidade),
                                data_inicio,
                                "Em andamento"
                            )
                        )

                st.success("Produção registrada com sucesso!")
                st.rerun()

            except Exception as erro:
                st.error(f"Erro ao registrar produção: {erro}")

except Exception as erro:
    st.error("Erro ao carregar os veículos.")
    st.exception(erro)

st.divider()

# Atualização de status
st.subheader("Atualizar Produção")

try:
    _, producoes = consultar("""
        SELECT
            p.id_producao,
            v.modelo,
            p.quantidade,
            p.status
        FROM producao p
        INNER JOIN veiculos v
            ON p.id_veiculo = v.id_veiculo
        WHERE p.status = 'Em andamento'
        ORDER BY p.id_producao
    """)

    if not producoes:
        st.info("Não existem produções em andamento.")
    else:
        mapa_producoes = {
            f"Produção #{id_} — {modelo} ({qtd} unidade(s))": id_
            for id_, modelo, qtd, status in producoes
        }

        with st.form("form_atualizar_producao"):
            producao_escolhida = st.selectbox(
                "Selecione a produção",
                list(mapa_producoes.keys())
            )

            novo_status = st.selectbox(
                "Novo status",
                ["Em andamento", "Concluida", "Cancelada"]
            )

            confirmar_status = st.form_submit_button(
                "Atualizar status",
                use_container_width=True
            )

        if confirmar_status:
            id_producao = mapa_producoes[producao_escolhida]

            try:
                with conectar() as conexao:
                    with conexao.cursor() as cursor:

                        cursor.execute("""
                            SELECT id_veiculo, quantidade, status
                            FROM producao
                            WHERE id_producao = %s
                            FOR UPDATE
                        """, (id_producao,))

                        producao = cursor.fetchone()

                        if producao is None:
                            raise ValueError("Produção não encontrada.")

                        id_veiculo, quantidade, status_atual = producao

                        if status_atual != "Em andamento":
                            raise ValueError(
                                "Esta produção já foi atualizada."
                            )

                        if novo_status == "Concluida":
                            cursor.execute("""
                                UPDATE estoque
                                SET
                                    quantidade = quantidade + %s,
                                    ultima_atualizacao = CURRENT_TIMESTAMP
                                WHERE id_veiculo = %s
                            """, (quantidade, id_veiculo))

                            if cursor.rowcount == 0:
                                raise ValueError(
                                    "Registro de estoque não encontrado."
                                )

                            cursor.execute("""
                                UPDATE producao
                                SET
                                    status = %s,
                                    data_conclusao = CURRENT_DATE
                                WHERE id_producao = %s
                            """, (novo_status, id_producao))

                        elif novo_status == "Cancelada":
                            cursor.execute("""
                                UPDATE producao
                                SET status = %s
                                WHERE id_producao = %s
                            """, (novo_status, id_producao))

                        else:
                            st.info("A produção continua em andamento.")

                st.success("Produção atualizada com sucesso!")
                st.rerun()

            except Exception as erro:
                st.error(f"Erro ao atualizar produção: {erro}")

except Exception as erro:
    st.error("Erro ao carregar produções disponíveis.")
    st.exception(erro)

st.divider()
st.caption("Volkswagen Motors © 2026")
