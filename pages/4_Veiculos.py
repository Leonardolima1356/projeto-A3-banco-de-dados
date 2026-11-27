
import streamlit as st
import pandas as pd

from database.conexao import conectar, consultar


st.set_page_config(
    page_title="Veículos | Aurora Motors",
    page_icon="🚗",
    layout="wide"
)

st.title("Veículos")


# listar veículos
st.subheader("Veículos cadastrados")

veiculos = []
opcoes = {}

try:
    colunas, dados = consultar("""
        SELECT
            v.id_veiculo AS "ID",
            v.modelo AS "Modelo",
            v.marca AS "Marca",
            v.ano AS "Ano",
            v.cor AS "Cor",
            v.motor AS "Motor",
            v.preco AS "Preço (R$)",
            COALESCE(e.quantidade, 0) AS "Estoque"
        FROM veiculos v
        LEFT JOIN estoque e
            ON v.id_veiculo = e.id_veiculo
        ORDER BY v.modelo
    """)

    df = pd.DataFrame(dados, columns=colunas)

    st.dataframe(
        df,
        width="stretch",
        hide_index=True
    )

    total_estoque = int(df["Estoque"].sum()) if not df.empty else 0

    col1, col2 = st.columns(2)

    col1.metric("Modelos cadastrados", len(df))
    col2.metric("Veículos em estoque", total_estoque)

except Exception as erro:
    st.error(f"Erro ao consultar veículos: {erro}")


# cadastrar veículo
st.subheader("Cadastrar veículo")

with st.form("form_cadastrar_veiculo"):
    modelo = st.text_input("Modelo")

    col1, col2 = st.columns(2)

    with col1:
        marca = st.text_input(
            "Marca",
            value="Aurora"
        )

        ano = st.number_input(
            "Ano",
            min_value=1900,
            max_value=2100,
            value=2026,
            step=1
        )

        cor = st.text_input("Cor")

    with col2:
        motor = st.text_input("Motorização")

        preco = st.number_input(
            "Preço de venda (R$)",
            min_value=0.0,
            value=90000.0,
            step=1000.0
        )

    cadastrar = st.form_submit_button("Cadastrar veículo")

    if cadastrar:
        if not modelo.strip() or not marca.strip():
            st.error("Modelo e marca são obrigatórios.")
        else:
            try:
                # cadastrar veículo e estoque inicial
                with conectar() as conexao:
                    with conexao.cursor() as cursor:
                        cursor.execute("""
                            INSERT INTO veiculos
                            (modelo, marca, ano, cor, motor, preco)
                            VALUES (%s, %s, %s, %s, %s, %s)
                            RETURNING id_veiculo
                        """, (
                            modelo.strip(),
                            marca.strip(),
                            ano,
                            cor.strip() or None,
                            motor.strip() or None,
                            preco
                        ))

                        id_veiculo = cursor.fetchone()[0]

                        cursor.execute("""
                            INSERT INTO estoque
                            (id_veiculo, quantidade)
                            VALUES (%s, 0)
                        """, (id_veiculo,))

                st.success("Veículo cadastrado e registrado no estoque!")
                st.rerun()

            except Exception as erro:
                st.error(f"Erro ao cadastrar veículo: {erro}")


# buscar veículos para edição e exclusão
try:
    _, veiculos = consultar("""
        SELECT
            id_veiculo,
            modelo,
            marca,
            ano,
            cor,
            motor,
            preco
        FROM veiculos
        ORDER BY modelo
    """)

    opcoes = {
        f"{v[1]} - {v[2]} (ID: {v[0]})": v[0]
        for v in veiculos
    }

except Exception as erro:
    st.error(f"Erro ao carregar veículos: {erro}")


# editar veículo
st.subheader("Editar veículo")

if opcoes:
    selecionado = st.selectbox(
        "Selecione o veículo",
        list(opcoes.keys()),
        key="editar_veiculo"
    )

    id_veiculo = opcoes[selecionado]

    veiculo = next(
        v for v in veiculos
        if v[0] == id_veiculo
    )

    with st.form("form_editar_veiculo"):
        novo_modelo = st.text_input(
            "Modelo",
            value=veiculo[1]
        )

        nova_marca = st.text_input(
            "Marca",
            value=veiculo[2]
        )

        col1, col2 = st.columns(2)

        with col1:
            novo_ano = st.number_input(
                "Ano",
                min_value=1900,
                max_value=2100,
                value=int(veiculo[3])
            )

            nova_cor = st.text_input(
                "Cor",
                value=veiculo[4] or ""
            )

        with col2:
            novo_motor = st.text_input(
                "Motor",
                value=veiculo[5] or ""
            )

            novo_preco = st.number_input(
                "Preço (R$)",
                min_value=0.0,
                value=float(veiculo[6]),
                step=1000.0
            )

        atualizar = st.form_submit_button("Salvar alterações")

    if atualizar:
        if not novo_modelo.strip() or not nova_marca.strip():
            st.error("Modelo e marca são obrigatórios.")
        else:
            try:
                with conectar() as conexao:
                    with conexao.cursor() as cursor:

                        # Atualizar informações do veículo
                        cursor.execute("""
                            UPDATE veiculos
                            SET modelo = %s,
                                marca = %s,
                                ano = %s,
                                cor = %s,
                                motor = %s
                            WHERE id_veiculo = %s
                        """, (
                            novo_modelo.strip(),
                            nova_marca.strip(),
                            novo_ano,
                            nova_cor.strip() or None,
                            novo_motor.strip() or None,
                            id_veiculo
                        ))

                        # Atualizar preço através da procedure
                        cursor.execute("""
                            CALL atualizar_preco_veiculo(
                                    %s::INTEGER,
                                    %s::NUMERIC
                            )
                        """, (
                            int(id_veiculo),
                            float(novo_preco)
                        ))

                st.success("Veículo atualizado com sucesso!")
                st.rerun()

            except Exception as erro:
                st.error(f"Erro ao atualizar: {erro}")

else:
    st.info("Nenhum veículo cadastrado.")


# excluir veículo
st.subheader("Excluir veículo")

if opcoes:
    excluir = st.selectbox(
        "Selecione o veículo que deseja excluir",
        list(opcoes.keys()),
        key="excluir_veiculo"
    )

    confirmar = st.checkbox(
        "Confirmo que desejo excluir este veículo.",
        key="confirmar_exclusao_veiculo"
    )

    if st.button("Excluir veículo", type="secondary"):
        if confirmar:
            id_excluir = opcoes[excluir]

            try:
                # verificar histórico do veículo
                _, referencias = consultar("""
                    SELECT
                        EXISTS (
                            SELECT 1 FROM itens_venda
                            WHERE id_veiculo = %s
                        ),
                        EXISTS (
                            SELECT 1 FROM producao
                            WHERE id_veiculo = %s
                        )
                """, (id_excluir, id_excluir))

                vendido, produzido = referencias[0]

                if vendido or produzido:
                    st.error(
                        "Este veículo possui histórico de vendas "
                        "ou produção e não pode ser excluído."
                    )
                else:
                    # excluir veículo e estoque
                    with conectar() as conexao:
                        with conexao.cursor() as cursor:
                            cursor.execute("""
                                DELETE FROM estoque
                                WHERE id_veiculo = %s
                            """, (id_excluir,))

                            cursor.execute("""
                                DELETE FROM veiculos
                                WHERE id_veiculo = %s
                            """, (id_excluir,))

                    st.success("Veículo excluído!")
                    st.rerun()

            except Exception as erro:
                st.error(f"Não foi possível excluir: {erro}")
        else:
            st.warning("Confirme a exclusão antes de continuar.")
else:
    st.info("Não existem veículos para excluir.")