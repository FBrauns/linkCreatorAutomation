#!/usr/bin/env python3
"""
Zoom Link Creator - Automação
Automação para criação de reuniões no Zoom baseada em planilha Google Sheets

Autor: Assistente Claude
Data: 2024
"""

import sys
import os
import asyncio
import traceback
from pathlib import Path

# Adiciona o diretório src ao path
sys.path.append(os.path.join(os.path.dirname(__file__), 'src'))

try:
    from src.ui.main_window import MainWindow
    from src.utils.logger import app_logger
    from src.config.settings import Settings
except ImportError as e:
    print(f"Erro ao importar módulos: {e}")
    print("Certifique-se de que todas as dependências estão instaladas:")
    print("pip install -r requirements.txt")
    sys.exit(1)


def check_dependencies():
    """Verifica se as dependências estão instaladas"""
    missing_deps = []

    try:
        import playwright
    except ImportError:
        missing_deps.append("playwright")

    try:
        import gspread
    except ImportError:
        missing_deps.append("gspread")

    try:
        from dotenv import load_dotenv
    except ImportError:
        missing_deps.append("python-dotenv")

    try:
        from loguru import logger
    except ImportError:
        missing_deps.append("loguru")

    try:
        import pandas
    except ImportError:
        missing_deps.append("pandas")

    if missing_deps:
        print("❌ Dependências faltando:")
        for dep in missing_deps:
            print(f"  - {dep}")
        print("\nInstale as dependências com:")
        print("pip install -r requirements.txt")
        return False

    return True


def check_playwright_browsers():
    """Verifica se os browsers do Playwright estão instalados"""
    try:
        from playwright.sync_api import sync_playwright

        with sync_playwright() as p:
            # Tenta inicializar o browser
            browser = p.chromium.launch(headless=True)
            browser.close()
            return True

    except Exception as e:
        print("❌ Browsers do Playwright não instalados ou com problema:")
        print(f"  Erro: {e}")
        print("\nInstale os browsers com:")
        print("playwright install chromium")
        return False


def create_required_files():
    """Cria arquivos necessários se não existirem"""
    base_dir = Path(__file__).parent

    # Cria diretórios necessários
    dirs_to_create = [
        "logs",
        "screenshots",
        "credentials"
    ]

    for dir_name in dirs_to_create:
        dir_path = base_dir / dir_name
        if not dir_path.exists():
            dir_path.mkdir(parents=True, exist_ok=True)
            print(f"✓ Diretório criado: {dir_name}/")

    # Cria arquivo .env se não existir
    env_file = base_dir / ".env"
    if not env_file.exists():
        print("⚠️  Arquivo .env não encontrado. Será necessário configurar na interface.")

    # Verifica arquivo de credenciais
    cred_file = base_dir / "credentials" / "google-sheets-credentials.json"
    if not cred_file.exists():
        print("⚠️  Arquivo de credenciais do Google Sheets não encontrado.")
        print("   Configure na interface: Configurações > Google Sheets")


def main():
    """Função principal"""
    print("🚀 Iniciando Zoom Link Creator - Automação")
    print("=" * 50)

    # Verifica dependências
    print("📦 Verificando dependências...")
    if not check_dependencies():
        sys.exit(1)
    print("✓ Dependências OK")

    # Verifica browsers do Playwright
    print("🌐 Verificando browsers do Playwright...")
    if not check_playwright_browsers():
        print("\n💡 Para instalar os browsers do Playwright:")
        print("playwright install chromium")
        response = input("\nDeseja continuar mesmo assim? (y/n): ").lower()
        if response != 'y':
            sys.exit(1)
    else:
        print("✓ Browsers do Playwright OK")

    # Cria arquivos necessários
    print("📁 Verificando arquivos necessários...")
    create_required_files()
    print("✓ Estrutura de arquivos OK")

    # Carrega configurações
    print("⚙️  Carregando configurações...")
    try:
        # Apenas verifica se consegue carregar, sem validar se estão completas
        # A validação será feita quando o usuário tentar usar
        from dotenv import load_dotenv
        load_dotenv()
        print("✓ Configurações carregadas")
    except Exception as e:
        print(f"⚠️  Erro ao carregar configurações: {e}")
        print("   Configure na interface: Configurações")

    print("=" * 50)
    print("✨ Iniciando interface gráfica...")

    try:
        # Inicializa logger
        app_logger.info("Iniciando aplicação Zoom Link Creator")

        # Cria e executa interface
        app = MainWindow()
        app.run()

    except KeyboardInterrupt:
        print("\n🛑 Aplicação interrompida pelo usuário")
        app_logger.info("Aplicação interrompida pelo usuário")

    except Exception as e:
        print(f"\n❌ Erro fatal na aplicação: {e}")
        print("\nDetalhes do erro:")
        traceback.print_exc()
        app_logger.error(f"Erro fatal: {e}")
        app_logger.error(traceback.format_exc())

        input("\nPressione Enter para sair...")

    finally:
        app_logger.info("Aplicação finalizada")
        print("👋 Aplicação finalizada")


if __name__ == "__main__":
    main()