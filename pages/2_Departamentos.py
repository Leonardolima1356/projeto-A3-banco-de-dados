
import streamlit as st
import pandas as pd

from database.conexao import consultar, executar

st.set_page_config(
    page_title="Departamentos | Volkswagen Motors",
    page_icon="🏢",
    layout="wide"
)

st.title("🏢 Gerenciamento de Departamentos")
st.caption("Controle dos setores da Volkswagen Motors.")

st.divider()


# ==========================================
# LISTAR DEPARTAMENTOS
# ==========================================

st.subheader("Departamentos cadastrados")

def listar_departamentos():
    colunas, dados = consultar("""
        SELECT
            d.id_departamento AS "ID",
            d.nome AS "Departamento",
            d.descricao AS "Descrição",
            COUNT(f.id_funcionario) AS "Funcionários"
        FROM departamentos d
        LEFT JOIN funcionarios f
            ON d.id_departamento = f.id_departamento
        GROUP BY d.id_departamento
        ORDER BY d.nome
    """)

    return pd.DataFrame(dados, columns=colunas)


try:
    df = listar_departamentos()

    st.dataframe(
        df,
        use_container_width=True,
        hide_index=True
    )

    st.metric("Total de departamentos", len(df))

except Exception as erro:
    st.error(f"Erro ao consultar departamentos: {erro}")


st.divider()


# ==========================================
# CADASTRAR DEPARTAMENTO
# ==========================================

st.subheader("Cadastrar departamento")

with st.form("form_cadastrar_departamento"):

    nome = st.text_input("Nome do departamento")

    descricao = st.text_area("Descrição")

    cadastrar = st.form_submit_button(
        "Cadastrar departamento",
        use_container_width=True
    )

    if cadastrar:

        if not nome.strip():
            st.error("Informe o nome do departamento.")

        else:
            try:
                executar("""
                    INSERT INTO departamentos (nome, descricao)
                    VALUES (%s, %s)
                """, (
                    nome.strip(),
                    descricao.strip() or None
                ))

                st.success("Departamento cadastrado!")
                st.rerun()

            except Exception:
                st.error(
                    "Não foi possível cadastrar. "
                    "Verifique se o departamento já existe."
                )


st.divider()


# ==========================================
# EDITAR DEPARTAMENTO
# ==========================================

st.subheader("Editar departamento")

try:
    _, departamentos = consultar("""
        SELECT id_departamento, nome, descricao
        FROM departamentos
        ORDER BY nome
    """)

    if departamentos:

        opcoes = {
            f"{nome} (ID: {id})": id
            for id, nome, descricao in departamentos
        }

        selecionado = st.selectbox(
            "Selecione o departamento",
            list(opcoes.keys()),
            key="editar_departamento"
        )

        id_departamento = opcoes[selecionado]

        registro = next(
            d for d in departamentos
            if d[0] == id_departamento
        )

        with st.form("form_editar_departamento"):

            novo_nome = st.text_input(
                "Nome",
                value=registro[1]
            )

            nova_descricao = st.text_area(
                "Descrição",
                value=registro[2] or ""
            )

            atualizar = st.form_submit_button(
                "Salvar alterações",
                use_container_width=True
            )

            if atualizar:

                if not novo_nome.strip():
                    st.error("O nome é obrigatório.")

                else:
                    try:
                        executar("""
                            UPDATE departamentos
                            SET nome = %s,
                                descricao = %s
                            WHERE id_departamento = %s
                        """, (
                            novo_nome.strip(),
                            nova_descricao.strip() or None,
                            id_departamento
                        ))

                        st.success("Departamento atualizado!")
                        st.rerun()

                    except Exception:
                        st.error(
                            "Não foi possível atualizar. "
                            "Verifique se o nome já existe."
                        )

    else:
        st.info("Nenhum departamento cadastrado.")

except Exception as erro:
    st.error(f"Erro ao carregar departamentos: {erro}")


st.divider()


# ==========================================
# EXCLUIR DEPARTAMENTO
# ==========================================

st.subheader("Excluir departamento")

if departamentos:

    excluir = st.selectbox(
        "Selecione o departamento que deseja excluir",
        list(opcoes.keys()),
        key="excluir_departamento"
    )

    confirmar = st.checkbox(
        "Confirmo que desejo excluir este departamento."
    )

    if st.button("Excluir departamento"):

        if confirmar:

            try:
                executar("""
                    DELETE FROM departamentos
                    WHERE id_departamento = %s
                """, (opcoes[excluir],))

                st.success("Departamento excluído!")
                st.rerun()

            except Exception:
                st.error(
                    "Não foi possível excluir. "
                    "Verifique se existem funcionários vinculados."
                )

        else:
            st.warning("Confirme a exclusão primeiro.")
