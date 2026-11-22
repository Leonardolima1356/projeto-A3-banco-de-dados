
import streamlit as st
import pandas as pd

from datetime import date

from database.conexao import consultar, executar

st.set_page_config(
    page_title="Funcionários | Volkswagen Motors",
    page_icon="👥",
    layout="wide"
)

st.title("👥 Gerenciamento de Funcionários")
st.caption("Cadastro e controle dos colaboradores da montadora.")

st.divider()


# ==========================================
# BUSCAR DEPARTAMENTOS
# ==========================================

try:
    colunas_dep, dados_dep = consultar("""
        SELECT id_departamento, nome
        FROM departamentos
        ORDER BY nome
    """)

    departamentos = {
        nome: id_departamento
        for id_departamento, nome in dados_dep
    }

except Exception as erro:
    st.error(f"Erro ao buscar departamentos: {erro}")
    st.stop()


if not departamentos:
    st.warning("Cadastre um departamento antes de cadastrar funcionários.")
    st.stop()


# ==========================================
# LISTAR FUNCIONÁRIOS
# ==========================================

st.subheader("Funcionários cadastrados")

try:
    colunas, dados = consultar("""
        SELECT
            f.id_funcionario AS "ID",
            f.nome AS "Nome",
            f.cpf AS "CPF",
            f.email AS "E-mail",
            f.telefone AS "Telefone",
            f.cargo AS "Cargo",
            f.salario AS "Salário",
            f.data_admissao AS "Admissão",
            d.nome AS "Departamento"
        FROM funcionarios f
        INNER JOIN departamentos d
            ON f.id_departamento = d.id_departamento
        ORDER BY f.id_funcionario
    """)

    df = pd.DataFrame(dados, columns=colunas)

    st.dataframe(
        df,
        use_container_width=True,
        hide_index=True
    )

    st.metric("Total de funcionários", len(df))

except Exception as erro:
    st.error(f"Erro ao listar funcionários: {erro}")


st.divider()


# ==========================================
# CADASTRAR FUNCIONÁRIO
# ==========================================

st.subheader("Cadastrar novo funcionário")

with st.form("form_cadastro_funcionario"):

    nome = st.text_input("Nome completo")

    col1, col2 = st.columns(2)

    with col1:
        cpf = st.text_input("CPF", placeholder="000.000.000-00")
        email = st.text_input("E-mail")
        telefone = st.text_input("Telefone")

    with col2:
        cargo = st.text_input("Cargo")
        salario = st.number_input(
            "Salário (R$)",
            min_value=0.0,
            value=2000.0,
            step=100.0
        )

        departamento = st.selectbox(
            "Departamento",
            list(departamentos.keys())
        )

        data_admissao = st.date_input(
            "Data de admissão",
            value=date.today()
        )

    cadastrar = st.form_submit_button(
        "Cadastrar funcionário",
        use_container_width=True
    )

    if cadastrar:

        if not nome.strip() or not cpf.strip() or not cargo.strip():
            st.error("Preencha nome, CPF e cargo.")

        else:
            try:
                executar("""
                    INSERT INTO funcionarios
                    (nome, cpf, email, telefone, cargo,
                     salario, data_admissao, id_departamento)
                    VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
                """, (
                    nome.strip(),
                    cpf.strip(),
                    email.strip() or None,
                    telefone.strip() or None,
                    cargo.strip(),
                    salario,
                    data_admissao,
                    departamentos[departamento]
                ))

                st.success("Funcionário cadastrado com sucesso!")
                st.rerun()

            except Exception as erro:
                st.error(f"Não foi possível cadastrar: {erro}")


st.divider()


# ==========================================
# EDITAR FUNCIONÁRIO
# ==========================================

st.subheader("Editar funcionário")

try:
    _, funcionarios = consultar("""
        SELECT id_funcionario, nome
        FROM funcionarios
        ORDER BY nome
    """)

    if funcionarios:

        opcoes = {
            f"{nome} (ID: {id})": id
            for id, nome in funcionarios
        }

        selecionado = st.selectbox(
            "Selecione o funcionário",
            list(opcoes.keys()),
            key="editar_funcionario"
        )

        id_funcionario = opcoes[selecionado]

        _, registro = consultar("""
            SELECT
                nome, cpf, email, telefone, cargo,
                salario, data_admissao, id_departamento
            FROM funcionarios
            WHERE id_funcionario = %s
        """, (id_funcionario,))

        if registro:
            funcionario = registro[0]

            with st.form("form_editar_funcionario"):

                novo_nome = st.text_input(
                    "Nome",
                    value=funcionario[0]
                )

                novo_cpf = st.text_input(
                    "CPF",
                    value=funcionario[1]
                )

                novo_email = st.text_input(
                    "E-mail",
                    value=funcionario[2] or ""
                )

                novo_telefone = st.text_input(
                    "Telefone",
                    value=funcionario[3] or ""
                )

                novo_cargo = st.text_input(
                    "Cargo",
                    value=funcionario[4]
                )

                novo_salario = st.number_input(
                    "Salário",
                    min_value=0.0,
                    value=float(funcionario[5]),
                    step=100.0
                )

                nova_data = st.date_input(
                    "Data de admissão",
                    value=funcionario[6]
                )

                nomes_departamentos = list(departamentos.keys())

                departamento_atual = next(
                    (
                        nome for nome, id in departamentos.items()
                        if id == funcionario[7]
                    ),
                    nomes_departamentos[0]
                )

                novo_departamento = st.selectbox(
                    "Departamento",
                    nomes_departamentos,
                    index=nomes_departamentos.index(
                        departamento_atual
                    )
                )

                atualizar = st.form_submit_button(
                    "Salvar alterações",
                    use_container_width=True
                )

                if atualizar:

                    if not novo_nome.strip() or not novo_cpf.strip() or not novo_cargo.strip():
                        st.error("Preencha nome, CPF e cargo.")

                    else:
                        try:
                            executar("""
                                UPDATE funcionarios
                                SET nome = %s,
                                    cpf = %s,
                                    email = %s,
                                    telefone = %s,
                                    cargo = %s,
                                    salario = %s,
                                    data_admissao = %s,
                                    id_departamento = %s
                                WHERE id_funcionario = %s
                            """, (
                                novo_nome.strip(),
                                novo_cpf.strip(),
                                novo_email.strip() or None,
                                novo_telefone.strip() or None,
                                novo_cargo.strip(),
                                novo_salario,
                                nova_data,
                                departamentos[novo_departamento],
                                id_funcionario
                            ))

                            st.success("Funcionário atualizado!")
                            st.rerun()

                        except Exception as erro:
                            st.error(f"Erro ao atualizar: {erro}")

    else:
        st.info("Não existem funcionários para editar.")

except Exception as erro:
    st.error(f"Erro ao carregar edição: {erro}")


st.divider()


# ==========================================
# EXCLUIR FUNCIONÁRIO
# ==========================================

st.subheader("Excluir funcionário")

if funcionarios:

    funcionario_excluir = st.selectbox(
        "Selecione quem deseja excluir",
        list(opcoes.keys()),
        key="excluir_funcionario"
    )

    confirmar = st.checkbox(
        "Confirmo que desejo excluir este funcionário."
    )

    if st.button("Excluir funcionário", type="secondary"):

        if confirmar:

            try:
                executar("""
                    DELETE FROM funcionarios
                    WHERE id_funcionario = %s
                """, (opcoes[funcionario_excluir],))

                st.success("Funcionário excluído!")
                st.rerun()

            except Exception:
                st.error(
                    "Não foi possível excluir. "
                    "Verifique se o funcionário possui vendas vinculadas."
                )

        else:
            st.warning("Confirme a exclusão antes de continuar.")

else:
    st.info("Não existem funcionários para excluir.")
