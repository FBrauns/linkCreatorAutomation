import os
from dotenv import load_dotenv

load_dotenv()

class Settings:
    # Google Sheets Configuration
    GOOGLE_SHEETS_URL = os.getenv('GOOGLE_SHEETS_URL', '')
    GOOGLE_SHEETS_CREDENTIALS_PATH = os.getenv('GOOGLE_SHEETS_CREDENTIALS_PATH', './credentials/google-sheets-credentials.json')

    # Zoom Configuration
    ZOOM_EMAIL = os.getenv('ZOOM_EMAIL', '')
    ZOOM_PASSWORD = os.getenv('ZOOM_PASSWORD', '')

    # Automation Settings
    PROCESSING_DELAY = int(os.getenv('PROCESSING_DELAY', 5))
    MAX_RETRIES = int(os.getenv('MAX_RETRIES', 3))
    HEADLESS_MODE = os.getenv('HEADLESS_MODE', 'False').lower() == 'true'
    SCREENSHOTS_ON_ERROR = os.getenv('SCREENSHOTS_ON_ERROR', 'True').lower() == 'true'

    # Logging
    LOG_LEVEL = os.getenv('LOG_LEVEL', 'INFO')
    LOG_FILE = os.getenv('LOG_FILE', './logs/automation.log')

    # Spreadsheet Column Mapping
    COLUMNS = {
        'NOME_AULA': 0,      # Column A
        'DATA': 1,           # Column B
        'HORARIO': 2,        # Column C
        'DURACAO': 3,        # Column D
        'STATUS': 4,         # Column E
        'LINK_REUNIAO': 5,   # Column F
        'DATA_PROCESSAMENTO': 6  # Column G
    }

    # Status Constants
    STATUS_AGUARDANDO = 'Aguardando'
    STATUS_PROCESSANDO = 'Processando'
    STATUS_CONCLUIDO = 'Concluído'
    STATUS_ERRO = 'Erro'

    @classmethod
    def validate_required_settings(cls):
        """Valida se as configurações obrigatórias estão definidas"""
        required_settings = [
            ('GOOGLE_SHEETS_URL', cls.GOOGLE_SHEETS_URL),
            ('ZOOM_EMAIL', cls.ZOOM_EMAIL),
            ('ZOOM_PASSWORD', cls.ZOOM_PASSWORD),
        ]

        missing_settings = []
        for name, value in required_settings:
            if not value:
                missing_settings.append(name)

        if missing_settings:
            raise ValueError(f"Configurações obrigatórias não definidas: {', '.join(missing_settings)}")

        return True