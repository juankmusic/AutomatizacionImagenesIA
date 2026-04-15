from datetime import datetime


def get_current_timestamp() -> str:
    """
    Retorna la fecha y hora actual en formato ISO legible.
    """
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")