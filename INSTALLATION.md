# 🚀 Guia de Instalação e Execução - Zoom Link Creator

Este guia contém todos os comandos necessários para instalar o Python e executar o projeto na sua máquina.

## 1. **Instalar Python (se não tiver)**

### Windows:
```bash
# Opção 1: Baixe do site oficial
# https://www.python.org/downloads/
# Durante a instalação, marque "Add Python to PATH"

# Opção 2: Via chocolatey (se tiver):
choco install python

# Opção 3: Via winget:
winget install Python.Python.3.11
```

### Linux (Ubuntu/Debian):
```bash
sudo apt update
sudo apt install python3 python3-pip python3-venv python3-tk
```

### macOS:
```bash
# Via Homebrew:
brew install python

# Ou baixe do site oficial:
# https://www.python.org/downloads/
```

## 2. **Verificar instalação do Python**
```bash
python --version
# ou
python3 --version

pip --version
# ou
pip3 --version
```

Se os comandos acima funcionarem, o Python está instalado corretamente.

## 3. **Navegar para o projeto**
```bash
cd /mnt/c/Users/filip/projetos/linkCreatorAutomation
```

## 4. **Criar ambiente virtual (recomendado)**
```bash
# Criar ambiente virtual
python -m venv venv

# Ativar ambiente virtual:
# Windows:
venv\Scripts\activate

# Linux/macOS:
source venv/bin/activate
```

⚠️ **Importante**: Quando o ambiente virtual estiver ativo, você verá `(venv)` no início do prompt do terminal.

## 5. **Instalar dependências**
```bash
# Instalar dependências Python
pip install -r requirements.txt

# Instalar browsers do Playwright
playwright install chromium
```

## 6. **Executar o projeto**
```bash
python main.py
```

---

## 📋 **Comandos completos em sequência (copie e cole):**

### Para Windows:
```bash
cd /mnt/c/Users/filip/projetos/linkCreatorAutomation
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
playwright install chromium
python main.py
```

### Para Linux/macOS:
```bash
cd /mnt/c/Users/filip/projetos/linkCreatorAutomation
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
playwright install chromium
python main.py
```

---

## ⚠️ **Soluções para problemas comuns:**

### Python não encontrado:
- Verifique se Python está no PATH
- Tente `python3` em vez de `python`
- Reinicie o terminal após a instalação

### Pip não encontrado:
```bash
python -m ensurepip --upgrade
```

### Erro de permissão (Linux/macOS):
```bash
sudo chmod +x main.py
```

### Erro de dependências:
```bash
pip install --upgrade pip
pip install -r requirements.txt --force-reinstall
```

### Erro "No module named 'tkinter'" (Linux/WSL):
```bash
sudo apt update
sudo apt install python3-tk
```

### Erro "command not found" no Windows:
- Reinstale o Python marcando "Add Python to PATH"
- Ou adicione manualmente ao PATH: `C:\Python311\` e `C:\Python311\Scripts\`

### Browsers do Playwright não instalam:
```bash
# Se der erro, tente:
python -m playwright install chromium

# Ou com sudo (Linux/macOS):
sudo python -m playwright install chromium
```

---

## 🎯 **Próximos passos após executar:**

1. **A interface gráfica abrirá automaticamente**
2. **Clique em "Configurações"** para configurar:
   - Google Sheets (URL + arquivo de credenciais)
   - Zoom (email + senha)
   - Opções de automação
3. **Clique em "Atualizar Lista"** para carregar itens da planilha
4. **Clique em "Iniciar Processamento"** para começar a automação

---

## 📁 **Estrutura esperada após instalação:**

```
linkCreatorAutomation/
├── venv/                   # Ambiente virtual (criado após passo 4)
├── src/                    # Código fonte
├── credentials/            # Credenciais Google Sheets
├── logs/                   # Logs da aplicação
├── screenshots/            # Screenshots de erro
├── main.py                # Arquivo principal
├── requirements.txt       # Dependências
├── .env                   # Configurações
└── README.md             # Documentação
```

---

## 🔄 **Para executar novamente (após primeira instalação):**

```bash
cd /mnt/c/Users/filip/projetos/linkCreatorAutomation
# Windows:
venv\Scripts\activate
# Linux/macOS:
# source venv/bin/activate
python main.py
```

---

## 📞 **Verificação de funcionamento:**

Se tudo estiver correto, você deve ver:
1. ✅ Mensagens de verificação no terminal
2. 🖥️ Interface gráfica abrir
3. 📊 Possibilidade de clicar em "Configurações"

**Pronto para usar! 🎉**