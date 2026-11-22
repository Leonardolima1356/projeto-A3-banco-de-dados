
import os
import psycopg

from dotenv import load_dotenv

# Carrega as credenciais do arquivo .env
load_dotenv()


def conectar():
    """Estabelece conexão com o PostgreSQL do Aiven."""

    conexao = psycopg.connect(
        host=os.getenv("DB_HOST"),
        port=os.getenv("DB_PORT"),
        dbname=os.getenv("DB_NAME"),
        user=os.getenv("DB_USER"),
        password=os.getenv("DB_PASSWORD"),
        sslmode=os.getenv("DB_SSLMODE", "require"),
        connect_timeout=10
    )

    return conexao


def testar_conexao():
    """Verifica se o banco está acessível."""

    with conectar() as conexao:
        with conexao.cursor() as cursor:
            cursor.execute("SELECT current_database()")
            resultado = cursor.fetchone()

    return resultado[0]


def consultar(sql, parametros=None):
    """Executa uma consulta SQL e retorna os resultados."""

    with conectar() as conexao:
        with conexao.cursor() as cursor:
            cursor.execute(sql, parametros or ())

            if cursor.description:
                colunas = [desc[0] for desc in cursor.description]
                resultados = cursor.fetchall()

                return colunas, resultados

            return [], []


def executar(sql, parametros=None):
    """Executa INSERT, UPDATE ou DELETE no PostgreSQL."""

    with conectar() as conexao:
        with conexao.cursor() as cursor:
            cursor.execute(sql, parametros or ())
            return cursor.rowcount
