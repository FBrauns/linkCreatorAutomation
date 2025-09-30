import os
from loguru import logger
from src.config.settings import Settings

class Logger:
    _instance = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._configure_logger()
        return cls._instance

    def _configure_logger(self):
        """Configura o sistema de logging"""
        # Remove configuração padrão
        logger.remove()

        # Cria diretório de logs se não existir
        log_dir = os.path.dirname(Settings.LOG_FILE)
        if log_dir and not os.path.exists(log_dir):
            os.makedirs(log_dir)

        # Configuração para arquivo
        logger.add(
            Settings.LOG_FILE,
            level=Settings.LOG_LEVEL,
            format="{time:YYYY-MM-DD HH:mm:ss} | {level: <8} | {name}:{function}:{line} | {message}",
            rotation="10 MB",
            retention="30 days",
            compression="zip"
        )

        # Configuração para console
        logger.add(
            lambda msg: print(msg, end=""),
            level=Settings.LOG_LEVEL,
            format="<green>{time:HH:mm:ss}</green> | <level>{level: <8}</level> | <cyan>{name}</cyan>:<cyan>{function}</cyan>:<cyan>{line}</cyan> | <level>{message}</level>",
            colorize=True
        )

    def get_logger(self, name=None):
        """Retorna uma instância do logger com nome específico"""
        if name:
            return logger.bind(name=name)
        return logger

# Instância global do logger
app_logger = Logger().get_logger("automation")