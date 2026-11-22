
## Tecnologias Utilizadas
- Python
- Streamlit
- PostgreSQL
- Aiven
- DBeaver
- Pandas
- Psycopg
- GitHub

## Funcionalidades
- Dashboard com indicadores gerais.
- Cadastro e gerenciamento de funcionários.
- Gerenciamento de departamentos.
- Cadastro de clientes.
- Cadastro de veículos.
- Controle de estoque.
- Registro e consulta de vendas.
- Gerenciamento da produção.
- Relatórios gerenciais.

## Banco de Dados
O sistema utiliza PostgreSQL hospedado na plataforma Aiven. 
O banco de dados possui as seguintes tabelas:
- departamentos
- funcionarios
- clientes
- veiculos
- estoque
- vendas
- itens_venda
- producao

## Como Executar

### 1. Python
### 2. Clone ou baixe o projeto
### 3. Crie um ambiente virtual
```bash
python -m venv venv
```
### 4. Ative o ambiente virtual
Windows PowerShell:
```powershell
.\venv\Scripts\Activate.ps1
```
### 5. Instale as dependências
```bash
pip install -r requirements.txt
```
### 6. Configure o banco de dados
Crie um arquivo `.env` na pasta principal, utilizando o `.env.example` como modelo.
Preencha as credenciais do PostgreSQL.
### 7. Executar o sistema
```bash
streamlit run app.py
```
O sistema será aberto no navegador.

## Autores
Leonardo Gabriel Rodrigues de Lima
Miguel Stroparo Schefer

Projeto acadêmico — Volkswagen Motors.

## 📅 Ano

2026
