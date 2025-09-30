# Zoom Link Creator - Automação

Automação para criação de reuniões no Zoom baseada em planilha Google Sheets, desenvolvida em Python com Playwright.

## 📋 Funcionalidades

- ✅ Leitura de planilha Google Sheets como fila de trabalho
- ✅ Automação de criação de reuniões no Zoom via browser
- ✅ Interface gráfica amigável com Tkinter
- ✅ Processamento sequencial com retry automático
- ✅ Logs detalhados e screenshots de erro
- ✅ Configuração completa via interface
- ✅ Status em tempo real do processamento

## 🛠️ Instalação

### 1. Pré-requisitos

- Python 3.8 ou superior
- Pip (gerenciador de pacotes Python)

### 2. Instalação das dependências

```bash
# Clone ou baixe o projeto
cd linkCreatorAutomation

# Instale as dependências Python
pip install -r requirements.txt

# Instale os browsers do Playwright
playwright install chromium
```

### 3. Configuração inicial

1. Execute a aplicação:
```bash
python main.py
```

2. Na primeira execução, configure:
   - **Google Sheets**: URL da planilha e arquivo de credenciais
   - **Zoom**: Email e senha da conta
   - **Automação**: Intervalos, tentativas e opções

## 📊 Configuração do Google Sheets

### 1. Configurar API do Google Sheets

1. Acesse [Google Cloud Console](https://console.cloud.google.com)
2. Crie um projeto ou selecione existente
3. Habilite a **Google Sheets API**
4. Crie credenciais de **Conta de Serviço**
5. Baixe o arquivo JSON das credenciais
6. Salve na pasta `credentials/`

### 2. Estrutura da planilha

Sua planilha deve ter as seguintes colunas:

| A | B | C | D | E | F | G |
|---|---|---|---|---|---|---|
| Nome da Aula | Data | Horário | Duração | Status | Link da Reunião | Data de Processamento |
| Matemática Básica | 25/12/2024 | 14:30 | 60 | Aguardando | | |
| História Geral | 26/12/2024 | 10:00 | 90 | Aguardando | | |

#### Detalhes das colunas:

- **A - Nome da Aula**: Título que aparecerá na reunião
- **B - Data**: Formato DD/MM/AAAA
- **C - Horário**: Formato HH:MM (24h)
- **D - Duração**: Duração em minutos
- **E - Status**: `Aguardando`, `Processando`, `Concluído`, `Erro`
- **F - Link da Reunião**: Preenchido automaticamente
- **G - Data de Processamento**: Preenchido automaticamente

### 3. Compartilhamento

Compartilhe sua planilha com o email da conta de serviço (encontrado no arquivo JSON) com permissão de **Editor**.

## 🔧 Configuração do Zoom

1. Use uma conta Zoom válida
2. Recomenda-se criar uma conta dedicada para automação
3. Certifique-se de que a conta pode criar reuniões

## 🚀 Como usar

### Processamento automático

1. Configure todas as credenciais
2. Clique em **"Atualizar Lista"** para carregar itens
3. Clique em **"Iniciar Processamento"**
4. Acompanhe o progresso em tempo real

### Processamento manual

1. Selecione itens específicos na lista
2. Clique em **"Processar Selecionados"**
3. Apenas os itens selecionados serão processados

### Controles disponíveis

- **Pausar/Resumir**: Pausa temporariamente o processamento
- **Parar**: Interrompe completamente o processamento
- **Configurações**: Acessa janela de configurações
- **Atualizar Lista**: Recarrega itens da planilha

## 📁 Estrutura do projeto

```
linkCreatorAutomation/
├── src/
│   ├── services/           # Lógica de negócio
│   │   ├── google_sheets_service.py
│   │   ├── zoom_automation_service.py
│   │   └── queue_processor.py
│   ├── ui/                 # Interface gráfica
│   │   ├── main_window.py
│   │   └── config_window.py
│   ├── config/             # Configurações
│   │   └── settings.py
│   └── utils/              # Utilitários
│       ├── logger.py
│       └── helpers.py
├── credentials/            # Credenciais Google Sheets
├── logs/                   # Arquivos de log
├── screenshots/            # Screenshots de erro
├── main.py                # Arquivo principal
├── requirements.txt       # Dependências
├── .env                   # Variáveis de ambiente
└── README.md             # Este arquivo
```

## 🐛 Resolução de problemas

### Erro "Browsers não instalados"
```bash
playwright install chromium
```

### Erro de credenciais Google Sheets
- Verifique se o arquivo JSON está correto
- Confirme se a planilha foi compartilhada
- Teste a URL da planilha

### Erro de login no Zoom
- Verifique email e senha
- Tente fazer login manual primeiro
- Desative 2FA temporariamente se necessário

### Erro de dependências
```bash
pip install -r requirements.txt
```

## 📝 Logs e monitoramento

- **Logs**: Salvos em `logs/automation.log`
- **Screenshots**: Salvos em `screenshots/` quando há erro
- **Interface**: Logs em tempo real na aplicação

## ⚠️ Considerações de segurança

- Credenciais são armazenadas localmente no `.env`
- Use conta dedicada para automação
- Não compartilhe o arquivo `.env`
- Mantenha as credenciais seguras

## 🔄 Status dos itens

- **Aguardando**: Item pronto para processamento
- **Processando**: Item sendo processado no momento
- **Concluído**: Reunião criada com sucesso
- **Erro**: Falha no processamento (verificar logs)

## 💡 Dicas de uso

1. Teste com poucos itens primeiro
2. Use modo headless para processamento mais rápido
3. Configure delay adequado para evitar rate limiting
4. Monitore os logs para identificar problemas
5. Faça backup das configurações importantes

## 🤝 Suporte

Para problemas ou dúvidas:

1. Verifique os logs em `logs/automation.log`
2. Confira screenshots de erro em `screenshots/`
3. Teste conexões na tela de configurações
4. Valide estrutura da planilha

---

**Desenvolvido com Python + Playwright + Tkinter**