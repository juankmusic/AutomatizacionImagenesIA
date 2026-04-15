from pathlib import Path


def ensure_directory_exists(directory_path: str) -> Path:
    """
    Crea el directorio si no existe y retorna la ruta como Path.
    """
    path = Path(directory_path)
    path.mkdir(parents=True, exist_ok=True)
    return path