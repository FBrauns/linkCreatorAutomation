import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import os
from src.config.settings import Settings


class ConfigWindow:
    def __init__(self, parent):
        self.parent = parent
        self.window = tk.Toplevel(parent)
        self.setup_window()
        self.setup_ui()
        self.load_current_config()

    def setup_window(self):
        """Configura a janela"""
        self.window.title("Configurações")
        self.window.geometry("600x500")
        self.window.resizable(False, False)
        self.window.transient(self.parent)
        self.window.grab_set()

        # Centraliza janela
        self.window.update_idletasks()
        x = (self.window.winfo_screenwidth() // 2) - (600 // 2)
        y = (self.window.winfo_screenheight() // 2) - (500 // 2)
        self.window.geometry(f"600x500+{x}+{y}")

    def setup_ui(self):
        """Configura interface"""
        # Frame principal com padding
        main_frame = ttk.Frame(self.window, padding="20")
        main_frame.pack(fill=tk.BOTH, expand=True)

        # Notebook para abas
        notebook = ttk.Notebook(main_frame)
        notebook.pack(fill=tk.BOTH, expand=True, pady=(0, 20))

        # Aba Google Sheets
        self.setup_sheets_tab(notebook)

        # Aba Zoom
        self.setup_zoom_tab(notebook)

        # Aba Automação
        self.setup_automation_tab(notebook)

        # Botões de ação
        buttons_frame = ttk.Frame(main_frame)
        buttons_frame.pack(fill=tk.X)

        ttk.Button(buttons_frame, text="Testar Conexões", command=self.test_connections).pack(side=tk.LEFT, padx=(0, 10))
        ttk.Button(buttons_frame, text="Salvar", command=self.save_config).pack(side=tk.RIGHT, padx=(10, 0))
        ttk.Button(buttons_frame, text="Cancelar", command=self.window.destroy).pack(side=tk.RIGHT)

    def setup_sheets_tab(self, notebook):
        """Configura aba do Google Sheets"""
        sheets_frame = ttk.Frame(notebook, padding="20")
        notebook.add(sheets_frame, text="Google Sheets")

        # URL da planilha
        ttk.Label(sheets_frame, text="URL da Planilha:").grid(row=0, column=0, sticky=tk.W, pady=(0, 5))
        self.sheets_url_var = tk.StringVar()
        sheets_url_entry = ttk.Entry(sheets_frame, textvariable=self.sheets_url_var, width=70)
        sheets_url_entry.grid(row=1, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=(0, 15))

        # Arquivo de credenciais
        ttk.Label(sheets_frame, text="Arquivo de Credenciais:").grid(row=2, column=0, sticky=tk.W, pady=(0, 5))

        cred_frame = ttk.Frame(sheets_frame)
        cred_frame.grid(row=3, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=(0, 15))
        cred_frame.columnconfigure(0, weight=1)

        self.cred_path_var = tk.StringVar()
        cred_entry = ttk.Entry(cred_frame, textvariable=self.cred_path_var, width=50)
        cred_entry.grid(row=0, column=0, sticky=(tk.W, tk.E), padx=(0, 10))

        ttk.Button(cred_frame, text="Procurar", command=self.browse_credentials).grid(row=0, column=1)

        # Instruções
        instructions = """Instruções para configurar o Google Sheets:

1. Acesse o Google Cloud Console (console.cloud.google.com)
2. Crie um novo projeto ou selecione um existente
3. Habilite a API do Google Sheets
4. Crie credenciais de conta de serviço (Service Account)
5. Baixe o arquivo JSON das credenciais
6. Compartilhe sua planilha com o email da conta de serviço
7. Copie a URL da planilha e o caminho do arquivo de credenciais acima

Estrutura esperada da planilha:
- Coluna A: Nome da Aula
- Coluna B: Data (DD/MM/AAAA)
- Coluna C: Horário (HH:MM)
- Coluna D: Duração (minutos)
- Coluna E: Status
- Coluna F: Link da Reunião (preenchido automaticamente)
- Coluna G: Data de Processamento (preenchido automaticamente)"""

        instructions_text = tk.Text(sheets_frame, height=12, width=70, wrap=tk.WORD, state=tk.DISABLED)
        instructions_text.grid(row=4, column=0, columnspan=2, sticky=(tk.W, tk.E, tk.N, tk.S), pady=(10, 0))

        instructions_text.config(state=tk.NORMAL)
        instructions_text.insert(1.0, instructions)
        instructions_text.config(state=tk.DISABLED)

        sheets_frame.columnconfigure(0, weight=1)

    def setup_zoom_tab(self, notebook):
        """Configura aba do Zoom"""
        zoom_frame = ttk.Frame(notebook, padding="20")
        notebook.add(zoom_frame, text="Zoom")

        # Email
        ttk.Label(zoom_frame, text="Email do Zoom:").grid(row=0, column=0, sticky=tk.W, pady=(0, 5))
        self.zoom_email_var = tk.StringVar()
        ttk.Entry(zoom_frame, textvariable=self.zoom_email_var, width=50).grid(row=1, column=0, sticky=(tk.W, tk.E), pady=(0, 15))

        # Senha
        ttk.Label(zoom_frame, text="Senha do Zoom:").grid(row=2, column=0, sticky=tk.W, pady=(0, 5))
        self.zoom_password_var = tk.StringVar()
        ttk.Entry(zoom_frame, textvariable=self.zoom_password_var, width=50, show="*").grid(row=3, column=0, sticky=(tk.W, tk.E), pady=(0, 15))

        # Aviso de segurança
        warning_frame = ttk.LabelFrame(zoom_frame, text="⚠️ Aviso de Segurança", padding="10")
        warning_frame.grid(row=4, column=0, sticky=(tk.W, tk.E), pady=(10, 0))

        warning_text = """Suas credenciais do Zoom são armazenadas localmente no arquivo .env.
Por questões de segurança:

• Use uma conta dedicada para automação
• Considere habilitar autenticação de dois fatores
• Mantenha suas credenciais seguras
• Não compartilhe o arquivo .env

A aplicação utilizará suas credenciais apenas para automatizar
a criação de reuniões no Zoom via navegador."""

        warning_label = ttk.Label(warning_frame, text=warning_text, justify=tk.LEFT, wraplength=500)
        warning_label.pack()

        zoom_frame.columnconfigure(0, weight=1)

    def setup_automation_tab(self, notebook):
        """Configura aba de automação"""
        auto_frame = ttk.Frame(notebook, padding="20")
        notebook.add(auto_frame, text="Automação")

        # Delay entre processamentos
        ttk.Label(auto_frame, text="Delay entre processamentos (segundos):").grid(row=0, column=0, sticky=tk.W, pady=(0, 5))
        self.delay_var = tk.StringVar()
        delay_spinbox = ttk.Spinbox(auto_frame, from_=1, to=60, textvariable=self.delay_var, width=10)
        delay_spinbox.grid(row=1, column=0, sticky=tk.W, pady=(0, 15))

        # Máximo de tentativas
        ttk.Label(auto_frame, text="Máximo de tentativas por item:").grid(row=2, column=0, sticky=tk.W, pady=(0, 5))
        self.retries_var = tk.StringVar()
        retries_spinbox = ttk.Spinbox(auto_frame, from_=1, to=10, textvariable=self.retries_var, width=10)
        retries_spinbox.grid(row=3, column=0, sticky=tk.W, pady=(0, 15))

        # Modo headless
        self.headless_var = tk.BooleanVar()
        headless_checkbox = ttk.Checkbutton(auto_frame, text="Executar em modo headless (sem janela do navegador)",
                                           variable=self.headless_var)
        headless_checkbox.grid(row=4, column=0, sticky=tk.W, pady=(0, 10))

        # Screenshots em erro
        self.screenshots_var = tk.BooleanVar()
        screenshots_checkbox = ttk.Checkbutton(auto_frame, text="Tirar screenshots quando houver erro",
                                              variable=self.screenshots_var)
        screenshots_checkbox.grid(row=5, column=0, sticky=tk.W, pady=(0, 15))

        # Nível de log
        ttk.Label(auto_frame, text="Nível de log:").grid(row=6, column=0, sticky=tk.W, pady=(0, 5))
        self.log_level_var = tk.StringVar()
        log_level_combo = ttk.Combobox(auto_frame, textvariable=self.log_level_var,
                                      values=["DEBUG", "INFO", "WARNING", "ERROR"], state="readonly")
        log_level_combo.grid(row=7, column=0, sticky=tk.W, pady=(0, 15))

        # Informações adicionais
        info_text = """Configurações de automação:

• Delay: Tempo de espera entre o processamento de cada item
• Tentativas: Número máximo de tentativas em caso de falha
• Headless: Executa o navegador em segundo plano (mais rápido)
• Screenshots: Salva imagens da tela quando ocorrem erros
• Log Level: Controla o nível de detalhes dos logs"""

        info_label = ttk.Label(auto_frame, text=info_text, justify=tk.LEFT, wraplength=500)
        info_label.grid(row=8, column=0, sticky=(tk.W, tk.N), pady=(20, 0))

        auto_frame.columnconfigure(0, weight=1)
        auto_frame.rowconfigure(8, weight=1)

    def browse_credentials(self):
        """Abre diálogo para selecionar arquivo de credenciais"""
        filename = filedialog.askopenfilename(
            title="Selecionar arquivo de credenciais",
            filetypes=[("JSON files", "*.json"), ("All files", "*.*")]
        )
        if filename:
            self.cred_path_var.set(filename)

    def load_current_config(self):
        """Carrega configuração atual"""
        self.sheets_url_var.set(Settings.GOOGLE_SHEETS_URL)
        self.cred_path_var.set(Settings.GOOGLE_SHEETS_CREDENTIALS_PATH)
        self.zoom_email_var.set(Settings.ZOOM_EMAIL)
        self.zoom_password_var.set(Settings.ZOOM_PASSWORD)
        self.delay_var.set(str(Settings.PROCESSING_DELAY))
        self.retries_var.set(str(Settings.MAX_RETRIES))
        self.headless_var.set(Settings.HEADLESS_MODE)
        self.screenshots_var.set(Settings.SCREENSHOTS_ON_ERROR)
        self.log_level_var.set(Settings.LOG_LEVEL)

    def save_config(self):
        """Salva configuração no arquivo .env"""
        try:
            # Validações básicas
            if not self.sheets_url_var.get().strip():
                messagebox.showerror("Erro", "URL da planilha é obrigatória")
                return

            if not self.zoom_email_var.get().strip():
                messagebox.showerror("Erro", "Email do Zoom é obrigatório")
                return

            if not self.zoom_password_var.get().strip():
                messagebox.showerror("Erro", "Senha do Zoom é obrigatória")
                return

            # Prepara conteúdo do .env
            env_content = f"""# Google Sheets Configuration
GOOGLE_SHEETS_URL={self.sheets_url_var.get().strip()}
GOOGLE_SHEETS_CREDENTIALS_PATH={self.cred_path_var.get().strip()}

# Zoom Configuration
ZOOM_EMAIL={self.zoom_email_var.get().strip()}
ZOOM_PASSWORD={self.zoom_password_var.get().strip()}

# Automation Settings
PROCESSING_DELAY={self.delay_var.get()}
MAX_RETRIES={self.retries_var.get()}
HEADLESS_MODE={str(self.headless_var.get())}
SCREENSHOTS_ON_ERROR={str(self.screenshots_var.get())}

# Logging
LOG_LEVEL={self.log_level_var.get()}
LOG_FILE=./logs/automation.log"""

            # Salva arquivo .env
            env_path = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), '.env')
            with open(env_path, 'w', encoding='utf-8') as f:
                f.write(env_content)

            messagebox.showinfo("Sucesso", "Configurações salvas com sucesso!\n\nReinicie a aplicação para aplicar as mudanças.")
            self.window.destroy()

        except Exception as e:
            messagebox.showerror("Erro", f"Erro ao salvar configurações:\n{str(e)}")

    def test_connections(self):
        """Testa conexões com os serviços"""
        try:
            # Janela de teste
            test_window = tk.Toplevel(self.window)
            test_window.title("Teste de Conexões")
            test_window.geometry("400x300")
            test_window.resizable(False, False)
            test_window.transient(self.window)
            test_window.grab_set()

            # Centraliza janela de teste
            test_window.update_idletasks()
            x = self.window.winfo_x() + (self.window.winfo_width() // 2) - 200
            y = self.window.winfo_y() + (self.window.winfo_height() // 2) - 150
            test_window.geometry(f"400x300+{x}+{y}")

            # Frame principal
            main_frame = ttk.Frame(test_window, padding="20")
            main_frame.pack(fill=tk.BOTH, expand=True)

            # Label de status
            status_label = ttk.Label(main_frame, text="Testando conexões...", font=("Arial", 12))
            status_label.pack(pady=(0, 20))

            # Progress bar
            progress = ttk.Progressbar(main_frame, mode='indeterminate')
            progress.pack(fill=tk.X, pady=(0, 20))
            progress.start()

            # Text widget para resultados
            results_text = tk.Text(main_frame, height=10, width=50, state=tk.DISABLED)
            results_text.pack(fill=tk.BOTH, expand=True)

            # Botão fechar
            close_button = ttk.Button(main_frame, text="Fechar", command=test_window.destroy, state=tk.DISABLED)
            close_button.pack(pady=(10, 0))

            def add_result(message, success=None):
                results_text.config(state=tk.NORMAL)
                if success is True:
                    results_text.insert(tk.END, f"✓ {message}\n", "success")
                elif success is False:
                    results_text.insert(tk.END, f"✗ {message}\n", "error")
                else:
                    results_text.insert(tk.END, f"• {message}\n")
                results_text.see(tk.END)
                results_text.config(state=tk.DISABLED)
                test_window.update()

            # Configurar tags para cores
            results_text.tag_configure("success", foreground="green")
            results_text.tag_configure("error", foreground="red")

            def run_tests():
                try:
                    # Teste 1: Arquivo de credenciais
                    add_result("Verificando arquivo de credenciais...")
                    cred_path = self.cred_path_var.get().strip()
                    if os.path.exists(cred_path):
                        add_result("Arquivo de credenciais encontrado", True)
                    else:
                        add_result("Arquivo de credenciais não encontrado", False)

                    # Teste 2: Google Sheets (básico)
                    add_result("Testando URL da planilha...")
                    sheets_url = self.sheets_url_var.get().strip()
                    if "docs.google.com/spreadsheets" in sheets_url:
                        add_result("URL da planilha parece válida", True)
                    else:
                        add_result("URL da planilha pode estar inválida", False)

                    # Teste 3: Credenciais Zoom (básico)
                    add_result("Verificando credenciais do Zoom...")
                    email = self.zoom_email_var.get().strip()
                    password = self.zoom_password_var.get().strip()
                    if "@" in email and len(password) > 3:
                        add_result("Credenciais do Zoom preenchidas", True)
                    else:
                        add_result("Credenciais do Zoom incompletas", False)

                    # Finalizar
                    progress.stop()
                    status_label.config(text="Teste concluído")
                    close_button.config(state=tk.NORMAL)
                    add_result("\nTeste básico concluído. Para teste completo, salve as configurações e use 'Testar Conexões' na tela principal.")

                except Exception as e:
                    progress.stop()
                    status_label.config(text="Erro no teste")
                    close_button.config(state=tk.NORMAL)
                    add_result(f"Erro durante teste: {str(e)}", False)

            # Executa testes em thread
            import threading
            test_thread = threading.Thread(target=run_tests, daemon=True)
            test_thread.start()

        except Exception as e:
            messagebox.showerror("Erro", f"Erro ao executar teste:\n{str(e)}")