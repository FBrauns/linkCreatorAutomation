import re
import time
from datetime import datetime, timedelta
from typing import Optional, Tuple

def parse_date_time(date_str: str, time_str: str) -> Optional[datetime]:
    """
    Converte strings de data e hora para objeto datetime

    Args:
        date_str: Data no formato DD/MM/AAAA
        time_str: Hora no formato HH:MM

    Returns:
        datetime object ou None se inválido
    """
    try:
        # Parse da data
        date_parts = date_str.split('/')
        if len(date_parts) != 3:
            return None

        day, month, year = map(int, date_parts)

        # Parse da hora
        time_parts = time_str.split(':')
        if len(time_parts) != 2:
            return None

        hour, minute = map(int, time_parts)

        return datetime(year, month, day, hour, minute)

    except (ValueError, IndexError):
        return None

def format_duration(duration_minutes: int) -> str:
    """
    Formata duração em minutos para string legível

    Args:
        duration_minutes: Duração em minutos

    Returns:
        String formatada (ex: "1h 30m")
    """
    hours = duration_minutes // 60
    minutes = duration_minutes % 60

    if hours > 0:
        return f"{hours}h {minutes}m" if minutes > 0 else f"{hours}h"
    else:
        return f"{minutes}m"

def validate_email(email: str) -> bool:
    """
    Valida formato de email

    Args:
        email: String do email

    Returns:
        True se válido, False caso contrário
    """
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    return re.match(pattern, email) is not None

def safe_sleep(seconds: float, min_sleep: float = 0.5):
    """
    Sleep seguro com tempo mínimo

    Args:
        seconds: Segundos para dormir
        min_sleep: Tempo mínimo de sleep
    """
    sleep_time = max(seconds, min_sleep)
    time.sleep(sleep_time)

def extract_meeting_id_from_url(url: str) -> Optional[str]:
    """
    Extrai ID da reunião de uma URL do Zoom

    Args:
        url: URL da reunião do Zoom

    Returns:
        ID da reunião ou None se não encontrado
    """
    patterns = [
        r'/j/(\d+)',  # zoom.us/j/123456789
        r'meeting_id=(\d+)',  # meeting_id=123456789
        r'/webinar/(\d+)',  # webinar/123456789
    ]

    for pattern in patterns:
        match = re.search(pattern, url)
        if match:
            return match.group(1)

    return None

def is_future_datetime(dt: datetime) -> bool:
    """
    Verifica se a data/hora é no futuro

    Args:
        dt: Objeto datetime

    Returns:
        True se for futuro, False caso contrário
    """
    return dt > datetime.now()

def retry_with_backoff(func, max_retries: int = 3, backoff_factor: float = 1.0):
    """
    Executa função com retry e backoff exponencial

    Args:
        func: Função para executar
        max_retries: Número máximo de tentativas
        backoff_factor: Fator de backoff

    Returns:
        Resultado da função ou levanta a última exceção
    """
    last_exception = None

    for attempt in range(max_retries):
        try:
            return func()
        except Exception as e:
            last_exception = e
            if attempt < max_retries - 1:
                sleep_time = backoff_factor * (2 ** attempt)
                safe_sleep(sleep_time)

    raise last_exception

def sanitize_filename(filename: str) -> str:
    """
    Remove caracteres inválidos do nome do arquivo

    Args:
        filename: Nome do arquivo

    Returns:
        Nome do arquivo sanitizado
    """
    # Remove caracteres inválidos
    invalid_chars = r'<>:"/\\|?*'
    for char in invalid_chars:
        filename = filename.replace(char, '_')

    # Remove espaços extras e pontos no final
    filename = filename.strip('. ')

    return filename[:255]  # Limita tamanho do nome