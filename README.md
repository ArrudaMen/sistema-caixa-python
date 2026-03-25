#  Sistema de Frente de Caixa (PDV) - Python

Um Sistema de Ponto de Venda (PDV) completo desenvolvido do zero para gerenciar vendas diárias e histórico de um pequeno comércio local, substituindo o controle manual por papel e caneta.

# Funcionalidades

* **Frente de Caixa Intuitiva:** Interface gráfica moderna focada na agilidade do operador.
* **Carrinho Dinâmico:** Adição de itens, soma automática, cancelamento de último item e limpeza de pedido.
* **Gestão de Cardápio (CRUD):** Painel de administrador para adicionar, editar ou excluir produtos e preços direto pelo sistema.
* **Banco de Dados Local:** Utiliza SQLite para salvar todas as vendas de forma offline e segura, garantindo que não haja perda de dados em quedas de energia.
* **Relatórios e Fechamento:** Geração de relatórios de faturamento do dia atual e relatórios gerais históricos com filtro por data.
* **Exportação para Impressão:** Os relatórios são exportados automaticamente em formato `.txt` para fácil impressão térmica ou A4.

# Tecnologias Utilizadas

* **Python 3**
* **CustomTkinter:** Para a interface gráfica (GUI) com design moderno (Dark Mode).
* **SQLite3:** Para gerenciamento do banco de dados relacional (`.db`).
* **Auto-Py-To-Exe:** Para empacotar o software em um executável (`.exe`) autônomo, permitindo que o cliente final utilize o sistema sem precisar instalar o Python na máquina.

# Como testar o código-fonte

1. Clone o repositório:
`git clone https://github.com/ArrudaMen/sistema-caixa-python.git`
2. Instale a biblioteca da interface gráfica:
`pip install customtkinter`
3. Execute o arquivo principal:
`python Caixa.py`


*Projeto desenvolvido para aplicar conceitos de Sistemas de Informação em uma solução real de mercado.
