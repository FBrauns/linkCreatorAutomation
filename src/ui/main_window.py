import tkinter as tk
from tkinter import ttk, messagebox, scrolledtext
import threading
from datetime import datetime
from typing import List, Dict

from src.services.queue_processor import QueueProcessor, run_processor_async
from src.config.settings import Settings
from src.utils.logger import app_logger
from src.ui.config_window import ConfigWindow


class MainWindow:
    def __init__(self):
        self.root = tk.Tk()
        self.processor = QueueProcessor()
        self.config_window = None
        self.setup_ui()
        self.setup_callbacks()

    def setup_ui(self):
        """Configura a interface do usuário"""
        self.root.title("Zoom Link Creator - Automação")
        self.root.geometry("800x600")
        self.root.resizable(True, True)

        # Frame principal
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))

        # Configurar grid weights
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
        main_frame.columnconfigure(1, weight=1)

        # Título
        title_label = ttk.Label(main_frame, text="Automação de Criação de Links Zoom", font=("Arial", 16, "bold"))
        title_label.grid(row=0, column=0, columnspan=3, pady=(0, 20))

        # Frame de controles
        controls_frame = ttk.LabelFrame(main_frame, text="Controles", padding="10")
        controls_frame.grid(row=1, column=0, columnspan=3, sticky=(tk.W, tk.E), pady=(0, 10))
        controls_frame.columnconfigure(1, weight=1)

        # Botões de controle
        self.start_button = ttk.Button(controls_frame, text="Iniciar Processamento", command=self.start_processing)
        self.start_button.grid(row=0, column=0, padx=(0, 5))

        self.pause_button = ttk.Button(controls_frame, text="Pausar", command=self.pause_processing, state="disabled")
        self.pause_button.grid(row=0, column=1, padx=5)

        self.stop_button = ttk.Button(controls_frame, text="Parar", command=self.stop_processing, state="disabled")
        self.stop_button.grid(row=0, column=2, padx=5)

        self.config_button = ttk.Button(controls_frame, text="Configurações", command=self.open_config)
        self.config_button.grid(row=0, column=3, padx=(5, 0))

        # Frame de status
        status_frame = ttk.LabelFrame(main_frame, text="Status", padding="10")
        status_frame.grid(row=2, column=0, columnspan=3, sticky=(tk.W, tk.E), pady=(0, 10))
        status_frame.columnconfigure(1, weight=1)

        # Status atual
        ttk.Label(status_frame, text="Status:").grid(row=0, column=0, sticky=tk.W)
        self.status_label = ttk.Label(status_frame, text="Pronto", foreground="green")
        self.status_label.grid(row=0, column=1, sticky=tk.W, padx=(10, 0))

        # Barra de progresso
        ttk.Label(status_frame, text="Progresso:").grid(row=1, column=0, sticky=tk.W, pady=(5, 0))
        self.progress_var = tk.DoubleVar()
        self.progress_bar = ttk.Progressbar(status_frame, variable=self.progress_var, maximum=100)
        self.progress_bar.grid(row=1, column=1, sticky=(tk.W, tk.E), padx=(10, 0), pady=(5, 0))

        # Informações de progresso
        self.progress_label = ttk.Label(status_frame, text="0/0 itens processados")
        self.progress_label.grid(row=1, column=2, sticky=tk.W, padx=(10, 0), pady=(5, 0))

        # Frame de itens
        items_frame = ttk.LabelFrame(main_frame, text="Itens da Planilha", padding="10")
        items_frame.grid(row=3, column=0, columnspan=3, sticky=(tk.W, tk.E, tk.N, tk.S), pady=(0, 10))
        items_frame.columnconfigure(0, weight=1)
        items_frame.rowconfigure(1, weight=1)
        main_frame.rowconfigure(3, weight=1)

        # Botões de ação de itens
        items_controls_frame = ttk.Frame(items_frame)
        items_controls_frame.grid(row=0, column=0, sticky=(tk.W, tk.E), pady=(0, 10))

        self.refresh_button = ttk.Button(items_controls_frame, text="Atualizar Lista", command=self.refresh_items)
        self.refresh_button.grid(row=0, column=0, padx=(0, 5))

        self.process_selected_button = ttk.Button(items_controls_frame, text="Processar Selecionados",
                                                command=self.process_selected_items, state="disabled")
        self.process_selected_button.grid(row=0, column=1, padx=5)

        # Treeview para exibir itens
        columns = ("Nome da Aula", "Data", "Horário", "Duração", "Status", "Link")
        self.tree = ttk.Treeview(items_frame, columns=columns, show="headings", selectmode="extended")
        self.tree.grid(row=1, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))

        # Configurar cabeçalhos
        for col in columns:
            self.tree.heading(col, text=col)
            if col == "Nome da Aula":
                self.tree.column(col, width=200)
            elif col == "Link":
                self.tree.column(col, width=300)
            else:
                self.tree.column(col, width=100)

        # Scrollbar para treeview
        tree_scrollbar = ttk.Scrollbar(items_frame, orient="vertical", command=self.tree.yview)
        tree_scrollbar.grid(row=1, column=1, sticky=(tk.N, tk.S))
        self.tree.configure(yscrollcommand=tree_scrollbar.set)

        # Bind para seleção
        self.tree.bind("<<TreeviewSelect>>", self.on_tree_select)

        # Frame de logs
        logs_frame = ttk.LabelFrame(main_frame, text="Logs", padding="10")
        logs_frame.grid(row=4, column=0, columnspan=3, sticky=(tk.W, tk.E, tk.N, tk.S))
        logs_frame.columnconfigure(0, weight=1)
        logs_frame.rowconfigure(0, weight=1)
        main_frame.rowconfigure(4, weight=1)

        # Text widget para logs
        self.log_text = scrolledtext.ScrolledText(logs_frame, height=8, state="disabled")
        self.log_text.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))

        # Botão limpar logs
        clear_logs_button = ttk.Button(logs_frame, text="Limpar Logs", command=self.clear_logs)
        clear_logs_button.grid(row=1, column=0, pady=(5, 0))

    def setup_callbacks(self):
        """Configura callbacks do processador"""
        self.processor.set_status_callback(self.update_status)
        self.processor.set_progress_callback(self.update_progress)

    def start_processing(self):
        """Inicia o processamento"""
        try:
            self.log_message("Iniciando processamento...")

            # Desabilita/habilita botões
            self.start_button.config(state="disabled")
            self.pause_button.config(state="normal")
            self.stop_button.config(state="normal")
            self.process_selected_button.config(state="disabled")

            # Executa inicialização e processamento em thread separada
            def init_and_process():
                try:
                    # Executa inicialização
                    import asyncio
                    loop = asyncio.new_event_loop()
                    asyncio.set_event_loop(loop)
                    loop.run_until_complete(self.processor.initialize())

                    # Inicia processamento
                    run_processor_async(self.processor, 'start_processing')

                except Exception as e:
                    self.root.after(0, lambda: self.handle_error(f"Erro na inicialização: {e}"))

            thread = threading.Thread(target=init_and_process, daemon=True)
            thread.start()

        except Exception as e:
            self.handle_error(f"Erro ao iniciar processamento: {e}")

    def pause_processing(self):
        """Pausa/resume o processamento"""
        try:
            if self.processor.is_paused:
                self.processor.resume_processing()
                self.pause_button.config(text="Pausar")
                self.log_message("Processamento resumido")
            else:
                self.processor.pause_processing()
                self.pause_button.config(text="Resumir")
                self.log_message("Processamento pausado")

        except Exception as e:
            self.handle_error(f"Erro ao pausar/resumir: {e}")

    def stop_processing(self):
        """Para o processamento"""
        try:
            self.processor.stop_processing()
            self.log_message("Processamento interrompido")

            # Restaura estado dos botões
            self.start_button.config(state="normal")
            self.pause_button.config(state="disabled", text="Pausar")
            self.stop_button.config(state="disabled")
            self.process_selected_button.config(state="normal")

        except Exception as e:
            self.handle_error(f"Erro ao parar processamento: {e}")

    def process_selected_items(self):
        """Processa apenas os itens selecionados"""
        try:
            selected_items = self.tree.selection()
            if not selected_items:
                messagebox.showwarning("Aviso", "Selecione pelo menos um item para processar")
                return

            # Obtém índices das linhas selecionadas
            row_indices = []
            for item_id in selected_items:
                item_values = self.tree.item(item_id)['values']
                # O índice da linha está armazenado como tag
                row_index = int(self.tree.item(item_id)['tags'][0]) if self.tree.item(item_id)['tags'] else None
                if row_index:
                    row_indices.append(row_index)

            if not row_indices:
                messagebox.showerror("Erro", "Não foi possível obter índices dos itens selecionados")
                return

            self.log_message(f"Processando {len(row_indices)} itens selecionados...")

            # Desabilita botões
            self.start_button.config(state="disabled")
            self.process_selected_button.config(state="disabled")
            self.stop_button.config(state="normal")

            # Executa em thread separada
            def init_and_process():
                try:
                    import asyncio
                    loop = asyncio.new_event_loop()
                    asyncio.set_event_loop(loop)
                    loop.run_until_complete(self.processor.initialize())
                    loop.run_until_complete(self.processor.process_specific_items(row_indices))
                except Exception as e:
                    self.root.after(0, lambda: self.handle_error(f"Erro no processamento: {e}"))

            thread = threading.Thread(target=init_and_process, daemon=True)
            thread.start()

        except Exception as e:
            self.handle_error(f"Erro ao processar itens selecionados: {e}")

    def refresh_items(self):
        """Atualiza lista de itens da planilha"""
        try:
            self.log_message("Atualizando lista de itens...")

            # Limpa treeview
            for item in self.tree.get_children():
                self.tree.delete(item)

            # Carrega itens em thread separada
            def load_items():
                try:
                    # Verifica se as configurações básicas estão definidas
                    if not Settings.GOOGLE_SHEETS_URL:
                        self.root.after(0, lambda: self.handle_error("Configure a URL da planilha em Configurações"))
                        return

                    # Conecta ao Google Sheets
                    sheets_service = self.processor.sheets_service
                    sheets_service.connect_to_spreadsheet(Settings.GOOGLE_SHEETS_URL)

                    # Busca todos os itens
                    items = sheets_service.get_all_items()

                    # Atualiza UI na thread principal
                    self.root.after(0, lambda: self.populate_items(items))

                except Exception as e:
                    self.root.after(0, lambda: self.handle_error(f"Erro ao carregar itens: {e}"))

            thread = threading.Thread(target=load_items, daemon=True)
            thread.start()

        except Exception as e:
            self.handle_error(f"Erro ao atualizar lista: {e}")

    def populate_items(self, items: List[Dict]):
        """Popula treeview com itens"""
        try:
            for item in items:
                # Trunca link se muito longo
                link = item.get('link_reuniao', '')
                if len(link) > 50:
                    link = link[:47] + "..."

                # Insere item no treeview
                item_id = self.tree.insert("", "end", values=(
                    item['nome_aula'],
                    item['data'],
                    item['horario'],
                    item['duracao'],
                    item['status'],
                    link
                ), tags=(str(item['row_index']),))

                # Colorir por status
                if item['status'] == Settings.STATUS_CONCLUIDO:
                    self.tree.set(item_id, "Status", "✓ " + item['status'])
                elif item['status'] == Settings.STATUS_ERRO:
                    self.tree.set(item_id, "Status", "✗ " + item['status'])
                elif item['status'] == Settings.STATUS_PROCESSANDO:
                    self.tree.set(item_id, "Status", "⏳ " + item['status'])

            self.log_message(f"Lista atualizada: {len(items)} itens carregados")

        except Exception as e:
            self.handle_error(f"Erro ao popular lista: {e}")

    def on_tree_select(self, event):
        """Callback para seleção no treeview"""
        selected_items = self.tree.selection()
        if selected_items and not self.processor.is_running:
            self.process_selected_button.config(state="normal")
        else:
            self.process_selected_button.config(state="disabled")

    def open_config(self):
        """Abre janela de configurações"""
        if self.config_window is None or not self.config_window.window.winfo_exists():
            self.config_window = ConfigWindow(self.root)
        else:
            self.config_window.window.lift()

    def update_status(self, status: str):
        """Atualiza status na interface"""
        def update():
            self.status_label.config(text=status)
            if "Erro" in status:
                self.status_label.config(foreground="red")
            elif "Processando" in status or "Pausado" in status:
                self.status_label.config(foreground="orange")
            elif "Concluído" in status or "Pronto" in status:
                self.status_label.config(foreground="green")
            else:
                self.status_label.config(foreground="blue")

        self.root.after(0, update)

    def update_progress(self, progress: float, current: int, total: int):
        """Atualiza barra de progresso"""
        def update():
            self.progress_var.set(progress)
            self.progress_label.config(text=f"{current}/{total} itens processados")

        self.root.after(0, update)

    def log_message(self, message: str):
        """Adiciona mensagem ao log"""
        def add_log():
            timestamp = datetime.now().strftime("%H:%M:%S")
            log_line = f"[{timestamp}] {message}\n"

            self.log_text.config(state="normal")
            self.log_text.insert(tk.END, log_line)
            self.log_text.see(tk.END)
            self.log_text.config(state="disabled")

        self.root.after(0, add_log)

    def clear_logs(self):
        """Limpa os logs"""
        self.log_text.config(state="normal")
        self.log_text.delete(1.0, tk.END)
        self.log_text.config(state="disabled")

    def handle_error(self, error_message: str):
        """Trata erros e exibe para o usuário"""
        self.log_message(f"ERRO: {error_message}")
        self.update_status(f"Erro: {error_message}")

        # Restaura estado dos botões
        self.start_button.config(state="normal")
        self.pause_button.config(state="disabled", text="Pausar")
        self.stop_button.config(state="disabled")
        self.process_selected_button.config(state="normal")

        messagebox.showerror("Erro", error_message)

    def on_closing(self):
        """Callback para fechamento da janela"""
        try:
            if self.processor.is_running:
                if messagebox.askokcancel("Fechar", "O processamento está em andamento. Deseja realmente fechar?"):
                    self.processor.stop_processing()
                    # Aguarda um pouco para o processamento parar
                    self.root.after(1000, self.root.destroy)
                return

            # Cleanup
            import asyncio
            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)
            loop.run_until_complete(self.processor.cleanup())

            self.root.destroy()

        except Exception as e:
            app_logger.error(f"Erro ao fechar aplicação: {e}")
            self.root.destroy()

    def run(self):
        """Executa a aplicação"""
        self.root.protocol("WM_DELETE_WINDOW", self.on_closing)

        # Não carrega itens automaticamente na startup
        # Usuário deve configurar primeiro e depois clicar em "Atualizar Lista"

        self.root.mainloop()