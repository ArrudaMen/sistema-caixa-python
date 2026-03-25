import os
import sqlite3
from datetime import datetime
import customtkinter as ctk
from tkinter import messagebox, filedialog

# --- CONFIGURAÇÕES DA TELA ---
ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")

diretorio_atual = os.path.dirname(os.path.abspath(__file__))
caminho_banco = os.path.join(diretorio_atual, 'banco_espetinho.db')

def conectar_banco():
    conexao = sqlite3.connect(caminho_banco)
    cursor = conexao.cursor()
    
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS vendas_diarias (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            data_hora TEXT,
            produto TEXT,
            quantidade INTEGER,
            valor_total REAL
        )
    ''')
    
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS cardapio (
            nome TEXT PRIMARY KEY,
            preco REAL
        )
    ''')
    
    cursor.execute("SELECT COUNT(*) FROM cardapio")
    if cursor.fetchone()[0] == 0:
        itens_padrao = [
            ('Espetinho 13', 13.0), ('Espetinho 15', 15.0),
            ('Refri Lata', 5.0), ('Refri Garrafa', 12.0),
            ('Cerveja Lata', 6.0), ('Heineken', 8.0), ('Bebida Quente', 5.0)
        ]
        cursor.executemany("INSERT INTO cardapio (nome, preco) VALUES (?, ?)", itens_padrao)
        
    conexao.commit()
    return conexao

def carregar_cardapio():
    conexao = conectar_banco()
    cursor = conexao.cursor()
    cursor.execute("SELECT nome, preco FROM cardapio ORDER BY preco DESC")
    itens = cursor.fetchall()
    conexao.close()
    return {nome: preco for nome, preco in itens}

produtos = carregar_cardapio()
carrinho_atual = []
total_venda_atual = 0.0

def atualizar_tela_cupom():
    caixa_texto.delete("1.0", "end")
    for item in carrinho_atual:
        caixa_texto.insert("end", f"{item['produto']} - R$ {item['preco']:.2f}\n")
    label_total.configure(text=f"TOTAL: R$ {total_venda_atual:.2f}")

def adicionar_item(nome_produto, preco):
    global total_venda_atual
    carrinho_atual.append({"produto": nome_produto, "preco": preco})
    total_venda_atual += preco
    atualizar_tela_cupom()

def remover_ultimo_item():
    global total_venda_atual
    if not carrinho_atual:
        messagebox.showwarning("Aviso", "O carrinho já está vazio!")
        return
    item_removido = carrinho_atual.pop()
    total_venda_atual -= item_removido["preco"]
    atualizar_tela_cupom()

def limpar_pedido():
    global total_venda_atual
    if not carrinho_atual:
        return
    carrinho_atual.clear()
    total_venda_atual = 0.0
    atualizar_tela_cupom()

def finalizar_venda():
    global total_venda_atual, carrinho_atual
    if not carrinho_atual:
        messagebox.showwarning("Aviso", "O carrinho está vazio!")
        return
        
    conexao = conectar_banco()
    cursor = conexao.cursor()
    data_hora = datetime.now().strftime("%d/%m/%Y %H:%M:%S")
    
    for item in carrinho_atual:
        cursor.execute('''
            INSERT INTO vendas_diarias (data_hora, produto, quantidade, valor_total)
            VALUES (?, ?, ?, ?)
        ''', (data_hora, item["produto"], 1, item["preco"]))
        
    conexao.commit()
    conexao.close()
    
    messagebox.showinfo("Sucesso", f"Venda de R$ {total_venda_atual:.2f} finalizada e salva!")
    limpar_pedido()

def abrir_fechamento_dia():
    conexao = conectar_banco()
    cursor = conexao.cursor()
    data_hoje = datetime.now().strftime("%d/%m/%Y")
    
    cursor.execute('''
        SELECT produto, SUM(quantidade), SUM(valor_total)
        FROM vendas_diarias
        WHERE data_hora LIKE ?
        GROUP BY produto
    ''', (f"{data_hoje}%",))
    
    vendas_hoje = cursor.fetchall()
    conexao.close()
    
    janela_relatorio = ctk.CTkToplevel(janela)
    janela_relatorio.title(f"Fechamento - {data_hoje}")
    janela_relatorio.geometry("400x500")
    janela_relatorio.attributes("-topmost", True)
    
    ctk.CTkLabel(janela_relatorio, text=f"RELATÓRIO DE HOJE", font=("Arial", 20, "bold")).pack(pady=15)
    
    if not vendas_hoje:
        ctk.CTkLabel(janela_relatorio, text="Nenhuma venda registrada hoje.", font=("Arial", 14)).pack(pady=20)
        return

    caixa_relatorio = ctk.CTkTextbox(janela_relatorio, width=350, height=300, font=("Arial", 14))
    caixa_relatorio.pack(pady=10)
    
    faturamento_total_dia = 0.0
    
    for linha in vendas_hoje:
        produto = linha[0]
        qtd = linha[1]
        valor_somado = linha[2]
        faturamento_total_dia += valor_somado
        caixa_relatorio.insert("end", f"{qtd}x {produto} (R$ {valor_somado:.2f})\n")
        
    caixa_relatorio.configure(state="disabled")
    ctk.CTkLabel(janela_relatorio, text=f"FATURAMENTO HOJE:\nR$ {faturamento_total_dia:.2f}", font=("Arial", 22, "bold"), text_color="#17a2b8").pack(pady=15)

# --- FUNÇÃO ATUALIZADA: RELATÓRIO GERAL COM DATAS E SALVAR COMO ---
def abrir_relatorio_geral():
    conexao = conectar_banco()
    cursor = conexao.cursor()
    
    # Extrai só a data (os 10 primeiros caracteres) e agrupa por dia e depois produto
    cursor.execute('''
        SELECT SUBSTR(data_hora, 1, 10) as data, produto, SUM(quantidade), SUM(valor_total)
        FROM vendas_diarias
        GROUP BY data, produto
        ORDER BY data DESC, SUM(quantidade) DESC
    ''')
    vendas_historico = cursor.fetchall()
    
    cursor.execute('SELECT SUM(valor_total) FROM vendas_diarias')
    resultado_total = cursor.fetchone()
    faturamento_total_historico = resultado_total[0] if resultado_total[0] else 0.0
    
    conexao.close()
    
    janela_geral = ctk.CTkToplevel(janela)
    janela_geral.title("Histórico Geral de Vendas")
    janela_geral.geometry("500x600")
    janela_geral.attributes("-topmost", True)
    
    ctk.CTkLabel(janela_geral, text=f"📊 HISTÓRICO COMPLETO", font=("Arial", 20, "bold")).pack(pady=10)
    
    caixa_relatorio = ctk.CTkTextbox(janela_geral, width=450, height=320, font=("Arial", 14))
    caixa_relatorio.pack(pady=10)
    
    texto_completo = "=== HISTORICO GERAL DE VENDAS ===\n"
    
    if not vendas_historico:
        caixa_relatorio.insert("end", "Nenhuma venda registrada no sistema ainda.")
        texto_completo += "\nNenhuma venda registrada."
    else:
        data_atual = ""
        for linha in vendas_historico:
            data = linha[0]
            produto = linha[1]
            qtd = linha[2]
            valor_somado = linha[3]
            
            # Se a data mudou, cria um cabeçalho bonitinho para o novo dia
            if data != data_atual:
                cabecalho_dia = f"\n📅 --- VENDAS DO DIA: {data} ---\n"
                caixa_relatorio.insert("end", cabecalho_dia)
                texto_completo += cabecalho_dia
                data_atual = data # Atualiza a data atual
                
            linha_txt = f"{qtd}x {produto} (R$ {valor_somado:.2f})\n"
            caixa_relatorio.insert("end", linha_txt)
            texto_completo += linha_txt
            
    caixa_relatorio.configure(state="disabled")
    texto_completo += f"\n============================\nTOTAL ACUMULADO GERAL: R$ {faturamento_total_historico:.2f}"
    
    ctk.CTkLabel(janela_geral, text=f"TOTAL ACUMULADO:\nR$ {faturamento_total_historico:.2f}", font=("Arial", 22, "bold"), text_color="#ffc107").pack(pady=10)

    def imprimir_relatorio():
        # Remove a janela do topo temporariamente para o Windows mostrar a tela de Salvar
        janela_geral.attributes("-topmost", False)
        try:
            # Abre a janela profissional do Windows para salvar o arquivo
            caminho_arquivo = filedialog.asksaveasfilename(
                defaultextension=".txt",
                initialfile="Relatorio_Espetinho.txt",
                title="Onde você quer salvar o relatório?",
                filetypes=[("Arquivos de Texto", "*.txt")]
            )
            
            if caminho_arquivo: # Se ele não cancelar a operação
                with open(caminho_arquivo, "w", encoding="utf-8") as arquivo:
                    arquivo.write(texto_completo)
                    
                os.startfile(caminho_arquivo)
                messagebox.showinfo("Sucesso", "Relatório salvo e aberto com sucesso!")
        except Exception as e:
            messagebox.showerror("Erro", f"Não foi possível salvar o arquivo: {e}")
            
        # Volta a janela para o topo
        janela_geral.attributes("-topmost", True)

    def zerar_sistema():
        janela_geral.attributes("-topmost", False) # Abaixa a guarda para a mensagem de erro
        resposta = messagebox.askyesno("⚠️ CUIDADO EXTREMO ⚠️", "Tem certeza absoluta que deseja APAGAR TODAS as vendas da história do sistema?\n\nIsso limpará os testes e zerará o caixa. Não tem como desfazer!")
        if resposta:
            conexao = conectar_banco()
            cursor = conexao.cursor()
            cursor.execute("DELETE FROM vendas_diarias")
            conexao.commit()
            conexao.close()
            messagebox.showinfo("Zeradinho!", "O sistema foi limpo com sucesso. Pronto para o trabalho real!")
            janela_geral.destroy()
        else:
            janela_geral.attributes("-topmost", True)

    frame_botoes_acao = ctk.CTkFrame(janela_geral, fg_color="transparent")
    frame_botoes_acao.pack(pady=10, fill="x")

    btn_imprimir = ctk.CTkButton(frame_botoes_acao, text="🖨️ IMPRIMIR / SALVAR", fg_color="#007bff", hover_color="#0056b3", height=40, font=("Arial", 12, "bold"), command=imprimir_relatorio)
    btn_imprimir.pack(side="left", padx=20, expand=True, fill="x")

    btn_zerar = ctk.CTkButton(frame_botoes_acao, text="🗑️ ZERAR SISTEMA", fg_color="#dc3545", hover_color="#c82333", height=40, font=("Arial", 12, "bold"), command=zerar_sistema)
    btn_zerar.pack(side="right", padx=20, expand=True, fill="x")


def abrir_gerenciamento():
    janela_gerenciar = ctk.CTkToplevel(janela)
    janela_gerenciar.title("Gerenciar Cardápio")
    janela_gerenciar.geometry("400x400")
    janela_gerenciar.attributes("-topmost", True)
    
    ctk.CTkLabel(janela_gerenciar, text="ADICIONAR OU EXCLUIR PRODUTO", font=("Arial", 16, "bold")).pack(pady=15)
    
    ctk.CTkLabel(janela_gerenciar, text="Nome Exato do Produto:", font=("Arial", 14)).pack(pady=5)
    entry_nome = ctk.CTkEntry(janela_gerenciar, width=250)
    entry_nome.pack(pady=5)
    
    ctk.CTkLabel(janela_gerenciar, text="Preço (Deixe vazio se for excluir):", font=("Arial", 14)).pack(pady=5)
    entry_preco = ctk.CTkEntry(janela_gerenciar, width=250)
    entry_preco.pack(pady=5)
    
    def salvar_produto():
        nome = entry_nome.get().strip()
        preco_str = entry_preco.get().replace(',', '.')
        
        if not nome or not preco_str:
            janela_gerenciar.attributes("-topmost", False)
            messagebox.showwarning("Erro", "Preencha o nome e o preço para salvar!")
            janela_gerenciar.attributes("-topmost", True)
            return
            
        try:
            preco = float(preco_str)
            conexao = conectar_banco()
            cursor = conexao.cursor()
            cursor.execute("REPLACE INTO cardapio (nome, preco) VALUES (?, ?)", (nome, preco))
            conexao.commit()
            conexao.close()
            janela_gerenciar.attributes("-topmost", False)
            messagebox.showinfo("Sucesso", f"'{nome}' salvo com sucesso!\nReinicie o sistema para ver o botão.")
            janela_gerenciar.destroy()
        except ValueError:
            janela_gerenciar.attributes("-topmost", False)
            messagebox.showerror("Erro", "Digite um valor numérico válido!")
            janela_gerenciar.attributes("-topmost", True)

    def excluir_produto():
        nome = entry_nome.get().strip()
        if not nome:
            janela_gerenciar.attributes("-topmost", False)
            messagebox.showwarning("Erro", "Preencha o nome do produto que deseja excluir!")
            janela_gerenciar.attributes("-topmost", True)
            return
            
        janela_gerenciar.attributes("-topmost", False)
        resposta = messagebox.askyesno("Confirmação", f"Tem certeza que deseja APAGAR '{nome}'?")
        if resposta:
            conexao = conectar_banco()
            cursor = conexao.cursor()
            cursor.execute("DELETE FROM cardapio WHERE nome = ?", (nome,))
            conexao.commit()
            linhas = cursor.rowcount
            conexao.close()
            
            if linhas > 0:
                messagebox.showinfo("Sucesso", f"'{nome}' apagado com sucesso!\nReinicie o sistema para atualizar a tela.")
                janela_gerenciar.destroy()
            else:
                messagebox.showerror("Erro", f"Produto '{nome}' não encontrado! Digite o nome exatamente como está no botão.")
                janela_gerenciar.attributes("-topmost", True)
        else:
            janela_gerenciar.attributes("-topmost", True)

    frame_botoes_acao = ctk.CTkFrame(janela_gerenciar, fg_color="transparent")
    frame_botoes_acao.pack(pady=20)

    btn_salvar = ctk.CTkButton(frame_botoes_acao, text="💾 SALVAR", fg_color="#ffc107", text_color="black", hover_color="#e0a800", height=40, font=("Arial", 12, "bold"), command=salvar_produto)
    btn_salvar.pack(side="left", padx=10)
    
    btn_excluir = ctk.CTkButton(frame_botoes_acao, text="🗑️ EXCLUIR", fg_color="#dc3545", hover_color="#c82333", height=40, font=("Arial", 12, "bold"), command=excluir_produto)
    btn_excluir.pack(side="right", padx=10)

# --- CONSTRUINDO A INTERFACE GRÁFICA ---
janela = ctk.CTk()
janela.title("PDV - Espetinho Dourado")
janela.geometry("850x700") 

titulo = ctk.CTkLabel(janela, text="SISTEMA DE CAIXA - ESPETINHO DOURADO", font=("Arial", 24, "bold"))
titulo.pack(pady=15)

frame_principal = ctk.CTkFrame(janela, fg_color="transparent")
frame_principal.pack(fill="both", expand=True, padx=20, pady=10)

frame_botoes = ctk.CTkFrame(frame_principal, width=450)
frame_botoes.pack(side="left", fill="both", expand=True, padx=10)

frame_cupom = ctk.CTkFrame(frame_principal, width=350)
frame_cupom.pack(side="right", fill="both", expand=True, padx=10)

label_cardapio = ctk.CTkLabel(frame_botoes, text="CLIQUE PARA VENDER", font=("Arial", 16, "bold"))
label_cardapio.pack(pady=10)

frame_scroll_produtos = ctk.CTkScrollableFrame(frame_botoes, width=400, height=320, fg_color="transparent")
frame_scroll_produtos.pack(pady=5, fill="both", expand=True)

for nome, preco in produtos.items():
    btn = ctk.CTkButton(frame_scroll_produtos, text=f"{nome} (R$ {preco:.2f})", height=40,
                        command=lambda n=nome, p=preco: adicionar_item(n, p))
    btn.pack(pady=5, padx=20, fill="x")

# --- ÁREA DE ADMINISTRAÇÃO ---
frame_patrao_linha1 = ctk.CTkFrame(frame_botoes, fg_color="transparent")
frame_patrao_linha1.pack(pady=5, fill="x")

btn_fechamento = ctk.CTkButton(frame_patrao_linha1, text="💰 FECHAMENTO HOJE", fg_color="#17a2b8", hover_color="#138496", height=40, font=("Arial", 12, "bold"), command=abrir_fechamento_dia)
btn_fechamento.pack(side="left", padx=5, expand=True, fill="x")

btn_gerenciar = ctk.CTkButton(frame_patrao_linha1, text="⚙️ GERENCIAR", fg_color="#6c757d", hover_color="#5a6268", height=40, font=("Arial", 12, "bold"), command=abrir_gerenciamento)
btn_gerenciar.pack(side="right", padx=5, expand=True, fill="x")

frame_patrao_linha2 = ctk.CTkFrame(frame_botoes, fg_color="transparent")
frame_patrao_linha2.pack(pady=5, fill="x", padx=5)

btn_geral = ctk.CTkButton(frame_patrao_linha2, text="📊 RELATÓRIO GERAL E OPÇÕES", fg_color="#6f42c1", hover_color="#59339d", height=45, font=("Arial", 12, "bold"), command=abrir_relatorio_geral)
btn_geral.pack(fill="x")

label_cupom = ctk.CTkLabel(frame_cupom, text="CUPOM FISCAL", font=("Arial", 16, "bold"))
label_cupom.pack(pady=10)

caixa_texto = ctk.CTkTextbox(frame_cupom, width=250, height=250, font=("Arial", 14))
caixa_texto.pack(pady=5, padx=10)

label_total = ctk.CTkLabel(frame_cupom, text="TOTAL: R$ 0.00", font=("Arial", 24, "bold"), text_color="#00FF00")
label_total.pack(pady=10)

btn_finalizar = ctk.CTkButton(frame_cupom, text="FINALIZAR VENDA", fg_color="#28a745", hover_color="#218838", height=50, font=("Arial", 16, "bold"), command=finalizar_venda)
btn_finalizar.pack(pady=5, fill="x", padx=10)

btn_remover = ctk.CTkButton(frame_cupom, text="APAGAR ÚLTIMO ITEM", fg_color="#d4a017", hover_color="#b58812", height=35, font=("Arial", 12, "bold"), command=remover_ultimo_item)
btn_remover.pack(pady=5, fill="x", padx=10)

btn_limpar = ctk.CTkButton(frame_cupom, text="LIMPAR PEDIDO", fg_color="#dc3545", hover_color="#c82333", height=35, font=("Arial", 12, "bold"), command=limpar_pedido)
btn_limpar.pack(pady=5, fill="x", padx=10)

janela.mainloop()