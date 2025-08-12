import psycopg2
from contextlib import contextmanager
import datetime
import tkinter as tk
from tkinter import ttk, messagebox, scrolledtext 


# --- Configurações do Banco de Dados ---
DB_NAME = "despesa_viagem"
DB_USER = "postgres"
DB_PASS = "vinibol"
DB_HOST = "localhost"
DB_PORT = "5432"

@contextmanager
def get_db_connection():
    """Gerencia a conexão com o banco de dados."""
    conn = None
    try:
        conn = psycopg2.connect(
            dbname=DB_NAME,
            user=DB_USER,
            password=DB_PASS,
            host=DB_HOST,
            port=DB_PORT
        )
        yield conn
    except psycopg2.Error as e:
        messagebox.showerror("Erro de Conexão", f"Não foi possível conectar ao banco de dados: {e}")
        if conn:
            conn.rollback()
        raise
    finally:
        if conn:
            conn.close()

# --- Classe da Aplicação com a Interface Gráfica ---
class AppViagens(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Gerenciador de Despesas de Viagem")
        self.geometry("800x600")

        self.notebook = ttk.Notebook(self)
        self.notebook.pack(expand=True, fill="both")

        self.criar_frame_viagem()
        self.criar_frame_despesa()
        self.criar_frame_relatorios()

    # --- Frame 1: Criar Viagem e Orçamento por Categoria ---
    def criar_frame_viagem(self):
        frame = ttk.Frame(self.notebook, padding=10)
        self.notebook.add(frame, text="Criar Viagem")

        # Seção para Criar Viagem
        ttk.Label(frame, text="Criar Nova Viagem", font=("Arial", 16)).pack(pady=10)
        
        ttk.Label(frame, text="Destino:").pack(anchor="w")
        self.destino_var = tk.StringVar()
        ttk.Entry(frame, textvariable=self.destino_var).pack(fill="x")

        ttk.Label(frame, text="Data de Início (YYYY-MM-DD):").pack(anchor="w", pady=(10, 0))
        self.data_inicio_var = tk.StringVar()
        ttk.Entry(frame, textvariable=self.data_inicio_var).pack(fill="x")

        ttk.Label(frame, text="Data de Fim (YYYY-MM-DD):").pack(anchor="w", pady=(10, 0))
        self.data_fim_var = tk.StringVar()
        ttk.Entry(frame, textvariable=self.data_fim_var).pack(fill="x")

        ttk.Label(frame, text="Orçamento Total:").pack(anchor="w", pady=(10, 0))
        self.orcamento_var = tk.StringVar()
        ttk.Entry(frame, textvariable=self.orcamento_var).pack(fill="x")
        
        ttk.Label(frame, text="Descrição:").pack(anchor="w", pady=(10, 0))
        self.descricao_var = tk.StringVar()
        ttk.Entry(frame, textvariable=self.descricao_var).pack(fill="x")

        ttk.Button(frame, text="Salvar Viagem", command=self.salvar_viagem).pack(pady=20)

        # Seção para Orçamento por Categoria
        ttk.Separator(frame, orient="horizontal").pack(fill="x", pady=10)
        ttk.Label(frame, text="Adicionar Orçamento por Categoria", font=("Arial", 16)).pack(pady=10)
        
        ttk.Label(frame, text="ID da Viagem:").pack(anchor="w")
        self.id_viagem_orcamento_var = tk.StringVar()
        ttk.Entry(frame, textvariable=self.id_viagem_orcamento_var).pack(fill="x")

        ttk.Label(frame, text="Categoria:").pack(anchor="w", pady=(10, 0))
        self.categoria_orcamento_var = tk.StringVar()
        ttk.Entry(frame, textvariable=self.categoria_orcamento_var).pack(fill="x")
        
        ttk.Label(frame, text="Valor Orçado:").pack(anchor="w", pady=(10, 0))
        self.valor_orcado_var = tk.StringVar()
        ttk.Entry(frame, textvariable=self.valor_orcado_var).pack(fill="x")
        
        ttk.Button(frame, text="Salvar Orçamento da Categoria", command=self.salvar_orcamento_categoria).pack(pady=20)

    def salvar_viagem(self):
        try:
            destino = self.destino_var.get()
            data_inicio = datetime.date.fromisoformat(self.data_inicio_var.get())
            data_fim = datetime.date.fromisoformat(self.data_fim_var.get())
            orcamento = float(self.orcamento_var.get())
            descricao = self.descricao_var.get()

            sql = "INSERT INTO viagens (destino, data_inicio, data_fim, orcamento, descricao) VALUES (%s, %s, %s, %s, %s);"
            with get_db_connection() as conn:
                with conn.cursor() as cur:
                    cur.execute(sql, (destino, data_inicio, data_fim, orcamento, descricao))
                    conn.commit()
                    messagebox.showinfo("Sucesso", f"Viagem para {destino} criada com sucesso!")
            
            self.limpar_campos_viagem()
            self.atualizar_lista_viagens()
        except ValueError:
            messagebox.showerror("Erro de Validação", "Verifique o formato das datas (YYYY-MM-DD) e o valor do orçamento.")
        except Exception as e:
            messagebox.showerror("Erro", f"Ocorreu um erro: {e}")

    def salvar_orcamento_categoria(self):
        try:
            id_viagem = int(self.id_viagem_orcamento_var.get())
            categoria = self.categoria_orcamento_var.get()
            valor_orcado = float(self.valor_orcado_var.get())
            
            sql = "INSERT INTO orcamento_categorias (id_viagem, categoria, valor_orcado) VALUES (%s, %s, %s);"
            with get_db_connection() as conn:
                with conn.cursor() as cur:
                    cur.execute(sql, (id_viagem, categoria, valor_orcado))
                    conn.commit()
                    messagebox.showinfo("Sucesso", f"Orçamento de R$ {valor_orcado:.2f} para a categoria '{categoria}' na viagem {id_viagem} salvo com sucesso!")

            self.id_viagem_orcamento_var.set("")
            self.categoria_orcamento_var.set("")
            self.valor_orcado_var.set("")
        except ValueError:
            messagebox.showerror("Erro de Validação", "Verifique se o ID da viagem e o valor do orçamento estão corretos.")
        except Exception as e:
            messagebox.showerror("Erro", f"Ocorreu um erro: {e}")

    def limpar_campos_viagem(self):
        self.destino_var.set("")
        self.data_inicio_var.set("")
        self.data_fim_var.set("")
        self.orcamento_var.set("")
        self.descricao_var.set("")

    # --- Frame 2: Adicionar Despesa ---
    def criar_frame_despesa(self):
        frame = ttk.Frame(self.notebook, padding=10)
        self.notebook.add(frame, text="Adicionar Despesa")

        ttk.Label(frame, text="Adicionar Nova Despesa", font=("Arial", 16)).pack(pady=10)
        
        ttk.Label(frame, text="ID da Viagem:").pack(anchor="w")
        self.id_viagem_despesa_var = tk.StringVar()
        ttk.Entry(frame, textvariable=self.id_viagem_despesa_var).pack(fill="x")
        
        ttk.Label(frame, text="Categoria:").pack(anchor="w", pady=(10, 0))
        self.categoria_var = tk.StringVar()
        ttk.Entry(frame, textvariable=self.categoria_var).pack(fill="x")

        ttk.Label(frame, text="Valor:").pack(anchor="w", pady=(10, 0))
        self.valor_var = tk.StringVar()
        ttk.Entry(frame, textvariable=self.valor_var).pack(fill="x")

        ttk.Label(frame, text="Data da Despesa (YYYY-MM-DD):").pack(anchor="w", pady=(10, 0))
        self.data_despesa_var = tk.StringVar()
        ttk.Entry(frame, textvariable=self.data_despesa_var).pack(fill="x")

        ttk.Label(frame, text="Descrição:").pack(anchor="w", pady=(10, 0))
        self.descricao_despesa_var = tk.StringVar()
        ttk.Entry(frame, textvariable=self.descricao_despesa_var).pack(fill="x")
        
        ttk.Label(frame, text="Forma de Pagamento:").pack(anchor="w", pady=(10, 0))
        self.forma_pagamento_var = tk.StringVar()
        ttk.Entry(frame, textvariable=self.forma_pagamento_var).pack(fill="x")
        
        ttk.Button(frame, text="Adicionar Despesa", command=self.adicionar_despesa).pack(pady=20)
        
        ttk.Button(frame, text="Listar Viagens Disponíveis", command=self.mostrar_lista_viagens_na_despesa).pack(pady=5)
        self.lista_despesas_text = scrolledtext.ScrolledText(frame, height=5)
        self.lista_despesas_text.pack(fill="both", expand=True)

    def adicionar_despesa(self):
        try:
            id_viagem = int(self.id_viagem_despesa_var.get())
            categoria = self.categoria_var.get()
            valor = float(self.valor_var.get())
            data_despesa = datetime.date.fromisoformat(self.data_despesa_var.get())
            descricao = self.descricao_despesa_var.get()
            forma_pagamento = self.forma_pagamento_var.get()

            sql = "CALL adicionar_despesa(%s, %s, %s, %s, %s, %s);"
            with get_db_connection() as conn:
                with conn.cursor() as cur:
                    cur.execute(sql, (id_viagem, categoria, valor, data_despesa, descricao, forma_pagamento))
                    conn.commit()
                    messagebox.showinfo("Sucesso", "Despesa adicionada com sucesso! Verifique se há avisos de orçamento.")

            self.limpar_campos_despesa()
        except (ValueError, psycopg2.Error) as e:
            messagebox.showerror("Erro", f"Entrada inválida ou erro no banco de dados: {e}")
            
    def limpar_campos_despesa(self):
        self.id_viagem_despesa_var.set("")
        self.categoria_var.set("")
        self.valor_var.set("")
        self.data_despesa_var.set("")
        self.descricao_despesa_var.set("")
        self.forma_pagamento_var.set("")

    def mostrar_lista_viagens_na_despesa(self):
        self.lista_despesas_text.delete(1.0, tk.END)
        sql = "SELECT id_viagem, destino, data_inicio FROM viagens ORDER BY id_viagem DESC;"
        with get_db_connection() as conn:
            with conn.cursor() as cur:
                cur.execute(sql)
                viagens = cur.fetchall()
                if not viagens:
                    self.lista_despesas_text.insert(tk.END, "Nenhuma viagem registrada ainda.")
                    return
                
                for viagem in viagens:
                    self.lista_despesas_text.insert(tk.END, f"ID: {viagem[0]} | Destino: {viagem[1]} | Início: {viagem[2]}\n")

    # --- Frame 3: Relatórios ---
    def criar_frame_relatorios(self):
        frame = ttk.Frame(self.notebook, padding=10)
        self.notebook.add(frame, text="Relatórios")
        
        ttk.Label(frame, text="Gerar Relatórios de Viagem", font=("Arial", 16)).pack(pady=10)

        self.tree = ttk.Treeview(frame, columns=("ID", "Destino", "Início", "Fim"), show="headings")
        self.tree.heading("ID", text="ID")
        self.tree.heading("Destino", text="Destino")
        self.tree.heading("Início", text="Data de Início")
        self.tree.heading("Fim", text="Data de Fim")
        self.tree.column("ID", width=50, anchor="center")
        self.tree.column("Destino", width=200, anchor="center")
        self.tree.column("Início", width=150, anchor="center")
        self.tree.column("Fim", width=150, anchor="center")
        self.tree.pack(fill="both", expand=True, pady=10)

        self.tree.bind("<<TreeviewSelect>>", self.on_viagem_select)

        self.btn_relatorio = ttk.Button(frame, text="Gerar Relatório da Viagem Selecionada", state=tk.DISABLED, command=self.exibir_relatorio_selecionado)
        self.btn_relatorio.pack(pady=10)

        self.relatorio_text = scrolledtext.ScrolledText(frame, height=15)
        self.relatorio_text.pack(fill="both", expand=True)

        self.atualizar_lista_viagens()

    def on_viagem_select(self, event):
        """Habilita o botão de relatório quando uma viagem é selecionada."""
        if self.tree.selection():
            self.btn_relatorio['state'] = tk.NORMAL
        else:
            self.btn_relatorio['state'] = tk.DISABLED

    def atualizar_lista_viagens(self):
        """Atualiza a lista de viagens na Treeview."""
        for item in self.tree.get_children():
            self.tree.delete(item)

        sql = "SELECT id_viagem, destino, data_inicio, data_fim FROM viagens ORDER BY data_inicio DESC;"
        with get_db_connection() as conn:
            with conn.cursor() as cur:
                cur.execute(sql)
                for row in cur.fetchall():
                    self.tree.insert("", tk.END, values=row)

    def exibir_relatorio_selecionado(self):
        """Exibe os relatórios da viagem selecionada."""
        selected_item = self.tree.focus()
        if not selected_item:
            messagebox.showwarning("Seleção Inválida", "Por favor, selecione uma viagem na lista.")
            return

        id_viagem = self.tree.item(selected_item, 'values')[0]
        self.relatorio_text.delete(1.0, tk.END)
        self.relatorio_text.insert(tk.END, f"--- Relatórios para a Viagem ID: {id_viagem} ---\n\n")

        sql_total = "SELECT calcular_total_despesas_viagem(%s);"
        with get_db_connection() as conn:
            with conn.cursor() as cur:
                cur.execute(sql_total, (id_viagem,))
                total = cur.fetchone()[0]
                self.relatorio_text.insert(tk.END, f"Total gasto na viagem: R$ {total:.2f}\n\n")

        self.relatorio_text.insert(tk.END, "--- Despesas por Categoria ---\n")
        sql_categoria = "SELECT categoria, SUM(valor) AS total_gasto FROM despesas WHERE id_viagem = %s GROUP BY categoria;"
        with get_db_connection() as conn:
            with conn.cursor() as cur:
                cur.execute(sql_categoria, (id_viagem,))
                for row in cur.fetchall():
                    self.relatorio_text.insert(tk.END, f"  - Categoria: {row[0]}, Total Gasto: R$ {row[1]:.2f}\n")
                self.relatorio_text.insert(tk.END, "\n")

        self.relatorio_text.insert(tk.END, "--- Comparativo de Orçamento vs. Gastos ---\n")
        sql_orcamento_comp = """
            SELECT
                oc.categoria,
                oc.valor_orcado,
                COALESCE(SUM(d.valor), 0) AS total_gasto,
                (COALESCE(SUM(d.valor), 0) / oc.valor_orcado) * 100 AS percentual_gasto
            FROM
                orcamento_categorias oc
            LEFT JOIN
                despesas d ON oc.id_viagem = d.id_viagem AND oc.categoria = d.categoria
            WHERE
                oc.id_viagem = %s
            GROUP BY
                oc.categoria, oc.valor_orcado;
        """
        with get_db_connection() as conn:
            with conn.cursor() as cur:
                cur.execute(sql_orcamento_comp, (id_viagem,))
                for row in cur.fetchall():
                    self.relatorio_text.insert(tk.END, f"  - Categoria: {row[0]} | Orçado: R$ {row[1]:.2f} | Gasto: R$ {row[2]:.2f} | Percentual: {row[3]:.2f}%\n")
                self.relatorio_text.insert(tk.END, "--------------------------------------------------------\n")

# --- Ponto de entrada da aplicação ---
if __name__ == "__main__":
    app = AppViagens()
    app.mainloop()
