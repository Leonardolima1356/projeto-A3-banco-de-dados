
import streamlit as st
import pandas as pd
from decimal import Decimal
from database.conexao import consultar, executar, conectar

st.set_page_config(
    page_title="Vendas - Volkswagen Motors",
    page_icon="💰",
    layout="wide"
)

st.title("💰 Gerenciamento de Vendas")
st.caption("Registro e consulta das vendas realizadas.")
st.divider()

# Histórico de vendas
st.subheader("Histórico de Vendas")

try:
    colunas, dados = consultar("""
        SELECT
            v.id_venda AS "Código",
            c.nome AS "Cliente",
            f.nome AS "Funcionário",
            ve.modelo AS "Veículo",
            iv.quantidade AS "Quantidade",
            iv.preco_unitario AS "Preço Unitário",
            v.valor_total AS "Valor Total",
            v.data_venda AS "Data",
            v.status AS "Status"
        FROM vendas v
        INNER JOIN clientes c
            ON v.id_cliente = c.id_cliente
        INNER JOIN funcionarios f
            ON v.id_funcionario = f.id_funcionario
        INNER JOIN itens_venda iv
            ON v.id_venda = iv.id_venda
        INNER JOIN veiculos ve
            ON iv.id_veiculo = ve.id_veiculo
        ORDER BY v.data_venda DESC
    """)

    df = pd.DataFrame(dados, columns=colunas)
    st.dataframe(df, use_container_width=True, hide_index=True)

except Exception as erro:
    st.error("Erro ao carregar o histórico de vendas.")
    st.exception(erro)

st.divider()

# Cadastro de venda
st.subheader("Registrar Nova Venda")

try:
    _, clientes = consultar("""
        SELECT id_cliente, nome
        FROM clientes
        ORDER BY nome
    """)

    _, funcionarios = consultar("""
        SELECT id_funcionario, nome
        FROM funcionarios
        ORDER BY nome
    """)

    _, veiculos = consultar("""
        SELECT
            v.id_veiculo,
            v.modelo,
            v.preco,
            e.quantidade
        FROM veiculos v
        INNER JOIN estoque e
            ON v.id_veiculo = e.id_veiculo
        ORDER BY v.modelo
    """)

    if not clientes or not funcionarios or not veiculos:
        st.warning(
            "Cadastre pelo menos um cliente, funcionário "
            "e veículo antes de registrar uma venda."
        )
    else:
        mapa_clientes = {
            f"{nome} (Código {id_})": id_
            for id_, nome in clientes
        }

        mapa_funcionarios = {
            f"{nome} (Código {id_})": id_
            for id_, nome in funcionarios
        }

        mapa_veiculos = {
            f"{modelo} — R$ {preco:.2f} — Estoque: {quantidade}": {
                "id": id_,
                "preco": preco,
                "estoque": quantidade
            }
            for id_, modelo, preco, quantidade in veiculos
        }

        with st.form("form_venda"):
            cliente_escolhido = st.selectbox(
                "Cliente",
                list(mapa_clientes.keys())
            )

            funcionario_escolhido = st.selectbox(
                "Funcionário responsável",
                list(mapa_funcionarios.keys())
            )

            veiculo_escolhido = st.selectbox(
                "Veículo",
                list(mapa_veiculos.keys())
            )

            quantidade = st.number_input(
                "Quantidade",
                min_value=1,
                value=1,
                step=1
            )

            dados_veiculo = mapa_veiculos[veiculo_escolhido]
            total = Decimal(str(dados_veiculo["preco"])) * int(quantidade)

            st.metric("Valor total", f"R$ {total:,.2f}")

            confirmar = st.form_submit_button(
                "Registrar venda",
                use_container_width=True
            )

        if confirmar:
            id_cliente = mapa_clientes[cliente_escolhido]
            id_funcionario = mapa_funcionarios[funcionario_escolhido]
            id_veiculo = dados_veiculo["id"]

            try:
                with conectar() as conexao:
                    with conexao.cursor() as cursor:

                        # Bloqueia a linha do estoque durante a operação
                        cursor.execute("""
                            SELECT
                                e.quantidade,
                                v.preco
                            FROM estoque e
                            INNER JOIN veiculos v
                                ON e.id_veiculo = v.id_veiculo
                            WHERE e.id_veiculo = %s
                            FOR UPDATE OF e
                        """, (id_veiculo,))

                        resultado = cursor.fetchone()

                        if resultado is None:
                            raise ValueError(
                                "Estoque não encontrado para este veículo."
                            )

                        estoque_atual, preco_atual = resultado

                        if int(quantidade) > estoque_atual:
                            raise ValueError(
                                f"Estoque insuficiente. "
                                f"Disponível: {estoque_atual} unidade(s)."
                            )

                        valor_total = (
                            Decimal(str(preco_atual)) * int(quantidade)
                        )

                        # Registra a venda
                        cursor.execute("""
                            INSERT INTO vendas (
                                id_cliente,
                                id_funcionario,
                                valor_total,
                                status
                            )
                            VALUES (%s, %s, %s, %s)
                            RETURNING id_venda
                        """, (
                            id_cliente,
                            id_funcionario,
                            valor_total,
                            "Concluida"
                        ))

                        id_venda = cursor.fetchone()[0]

                        # Registra o item vendido
                        cursor.execute("""
                            INSERT INTO itens_venda (
                                id_venda,
                                id_veiculo,
                                quantidade,
                                preco_unitario
                            )
                            VALUES (%s, %s, %s, %s)
                        """, (
                            id_venda,
                            id_veiculo,
                            int(quantidade),
                            preco_atual
                        ))

                        # Atualiza o estoque
                        cursor.execute("""
                            UPDATE estoque
                            SET
                                quantidade = quantidade - %s,
                                ultima_atualizacao = CURRENT_TIMESTAMP
                            WHERE id_veiculo = %s
                        """, (int(quantidade), id_veiculo))

                st.success(
                    f"Venda #{id_venda} registrada com sucesso!"
                )
                st.rerun()

            except Exception as erro:
                st.error(f"Não foi possível registrar a venda: {erro}")

except Exception as erro:
    st.error("Erro ao carregar os dados para a venda.")
    st.exception(erro)

st.divider()
st.caption("Volkswagen Motors © 2026")
