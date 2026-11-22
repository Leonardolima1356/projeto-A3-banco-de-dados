
from database.conexao import testar_conexao

try:
    banco = testar_conexao()

    print("Conexao realizada com sucesso!")
    print(f"Banco conectado: {banco}")

except Exception as erro:
    print("Nao foi possivel conectar ao banco.")
    print(f"Erro: {erro}")
