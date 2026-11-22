
import streamlit as st
import pandas as pd

from database.conexao import consultar, executar

st.set_page_config(
    page_title="Clientes | Volkswagen Motors",
    page_icon="👤",
    layout="wide"
)

st.title("👤 Gerenciamento de Clientes")
st.caption("Cadastro e relacionamento com os clientes da montadora.")

st.divider()


# ==========================================
# LISTAR CLIENTES
# ==========================================

st.subheader("Clientes cadastrados")

def listar_clientes():

    colunas, dados = consultar("""
        SELECT
            c.id_cliente AS "ID",
            c.nome AS "Nome",
            c.cpf AS "CPF",
            c.email AS "E-mail",
            c.telefone AS "Telefone",
            c.endereco AS "Endereço",
            COUNT(v.id_venda) AS "Total de vendas"
        FROM clientes c
        LEFT JOIN vendas v
            ON c.id_cliente = v.id_cliente
        GROUP BY c.id_cliente
        ORDER BY c.nome
    """)

    return pd.DataFrame(dados, columns=colunas)


try:
    df = listar_clientes()

    st.dataframe(
        df,
        use_container_width=True,
        hide_index=True
    )

    st.metric("Total de clientes", len(df))

except Exception as erro:
    st.error(f"Erro ao consultar clientes: {erro}")


st.divider()


# ==========================================
# CADASTRAR CLIENTE
# ==========================================

st.subheader("Cadastrar novo cliente")

with st.form("form_cadastrar_cliente"):

    nome = st.text_input("Nome completo")

    col1, col2 = st.columns(2)

    with col1:
        cpf = st.text_input(
            "CPF",
            placeholder="000.000.000-00"
        )

        email = st.text_input("E-mail")

    with col2:
        telefone = st.text_input("Telefone")

        endereco = st.text_input("Endereço")

    cadastrar = st.form_submit_button(
        "Cadastrar cliente",
        use_container_width=True
    )

    if cadastrar:

        if not nome.strip() or not cpf.strip():
            st.error("Nome e CPF são obrigatórios.")

        else:

            try:
                executar("""
                    INSERT INTO clientes
                    (nome, cpf, email, telefone, endereco)
                    VALUES (%s, %s, %s, %s, %s)
                """, (
                    nome.strip(),
                    cpf.strip(),
                    email.strip() or None,
                    telefone.strip() or None,
                    endereco.strip() or None
                ))

                st.success("Cliente cadastrado com sucesso!")
                st.rerun()

            except Exception as erro:
                st.error(
                    "Não foi possível cadastrar o cliente. "
                    "Verifique se o CPF já está cadastrado."
                )
                st.caption(str(erro))


st.divider()


# ==========================================
# EDITAR CLIENTE
# ==========================================

st.subheader("Editar cliente")

try:

    _, clientes = consultar("""
        SELECT
            id_cliente,
            nome,
            cpf,
            email,
            telefone,
            endereco
        FROM clientes
        ORDER BY nome
    """)

    if clientes:

        opcoes = {
            f"{cliente[1]} (ID: {cliente[0]})": cliente[0]
            for cliente in clientes
        }

        selecionado = st.selectbox(
            "Selecione o cliente",
            list(opcoes.keys()),
            key="editar_cliente"
        )

        id_cliente = opcoes[selecionado]

        cliente = next(
            c for c in clientes
            if c[0] == id_cliente
        )

        with st.form("form_editar_cliente"):

            novo_nome = st.text_input(
                "Nome completo",
                value=cliente[1]
            )

            novo_cpf = st.text_input(
                "CPF",
                value=cliente[2]
            )

            novo_email = st.text_input(
                "E-mail",
                value=cliente[3] or ""
            )

            novo_telefone = st.text_input(
                "Telefone",
                value=cliente[4] or ""
            )

            novo_endereco = st.text_input(
                "Endereço",
                value=cliente[5] or ""
            )

            atualizar = st.form_submit_button(
                "Salvar alterações",
                use_container_width=True
            )

            if atualizar:

                if not novo_nome.strip() or not novo_cpf.strip():
                    st.error("Nome e CPF são obrigatórios.")

                else:

                    try:
                        executar("""
                            UPDATE clientes
                            SET nome = %s,
                                cpf = %s,
                                email = %s,
                                telefone = %s,
                                endereco = %s
                            WHERE id_cliente = %s
                        """, (
                            novo_nome.strip(),
                            novo_cpf.strip(),
                            novo_email.strip() or None,
                            novo_telefone.strip() or None,
                            novo_endereco.strip() or None,
                            id_cliente
                        ))

                        st.success("Cliente atualizado!")
                        st.rerun()

                    except Exception as erro:
                        st.error("Não foi possível atualizar o cliente.")
                        st.caption(str(erro))

    else:
        st.info("Nenhum cliente cadastrado.")

except Exception as erro:
    st.error(f"Erro ao carregar clientes: {erro}")


st.divider()


# ==========================================
# EXCLUIR CLIENTE
# ==========================================

st.subheader("Excluir cliente")

if clientes:

    cliente_excluir = st.selectbox(
        "Selecione o cliente que deseja excluir",
        list(opcoes.keys()),
        key="excluir_cliente"
    )

    confirmar = st.checkbox(
        "Confirmo que desejo excluir este cliente."
    )

    if st.button("Excluir cliente"):

        if confirmar:

            try:
                executar("""
                    DELETE FROM clientes
                    WHERE id_cliente = %s
                """, (opcoes[cliente_excluir],))

                st.success("Cliente excluído com sucesso!")
                st.rerun()

            except Exception:
                st.error(
                    "Não foi possível excluir este cliente. "
                    "Verifique se ele possui vendas vinculadas."
                )

        else:
            st.warning("Confirme a exclusão antes de continuar.")

else:
    st.info("Não existem clientes para excluir.")
