# app/config.py
import os
from dataclasses import dataclass

from dotenv import load_dotenv

from app.models.enums import Resolution


load_dotenv()


@dataclass(frozen=True)
class Settings:
    """
    Configuración central del proyecto.
    Todos los valores se leen desde variables de entorno.
    """

    app_env: str
    app_name: str
    log_level: str
    max_attempts: int
    default_resolution: str
    temp_dir: str
    allowed_image_url_separator: str
    sheet_id: str
    sheet_name: str
    sheet_range: str
    google_api_key: str
    google_drive_folder_id: str
    gemini_model: str
    google_service_account_file: str


def _get_env_value(key: str, default: str = "") -> str:
    """
    Obtiene una variable de entorno como texto.
    """
    return os.getenv(key, default).strip()


def _get_env_int(key: str, default: int) -> int:
    """
    Obtiene una variable de entorno como entero.
    """
    raw_value = os.getenv(key, str(default)).strip()

    try:
        return int(raw_value)
    except ValueError as error:
        raise ValueError(
            f"La variable de entorno '{key}' debe ser numérica. "
            f"Valor recibido: '{raw_value}'."
        ) from error


def load_settings() -> Settings:
    """
    Carga y valida la configuración general del proyecto.
    """
    default_resolution = _get_env_value(
        key="DEFAULT_RESOLUTION",
        default=Resolution.RESOLUTION_2K.value,
    )

    valid_resolutions = {resolution.value for resolution in Resolution}
    if default_resolution not in valid_resolutions:
        raise ValueError(
            "La variable de entorno 'DEFAULT_RESOLUTION' no es válida. "
            f"Valores permitidos: {sorted(valid_resolutions)}."
        )

    settings = Settings(
        app_env=_get_env_value("APP_ENV", "development"),
        app_name=_get_env_value("APP_NAME", "PROYECTOIMAGENESIA"),
        log_level=_get_env_value("LOG_LEVEL", "INFO"),
        max_attempts=_get_env_int("MAX_ATTEMPTS", 3),
        default_resolution=default_resolution,
        temp_dir=_get_env_value("TEMP_DIR", "./temp"),
        allowed_image_url_separator=_get_env_value(
            "ALLOWED_IMAGE_URL_SEPARATOR",
            "|",
        ),
        sheet_id=_get_env_value("SHEET_ID"),
        sheet_name=_get_env_value("SHEET_NAME"),
        sheet_range=_get_env_value("SHEET_RANGE", "A:K"),
        google_api_key=_get_env_value("GOOGLE_API_KEY"),
        google_drive_folder_id=_get_env_value("GOOGLE_DRIVE_FOLDER_ID"),
        gemini_model=_get_env_value("GEMINI_MODEL"),
        google_service_account_file=_get_env_value("GOOGLE_SERVICE_ACCOUNT_FILE"),
    )

    if settings.max_attempts < 1:
        raise ValueError(
            "La variable de entorno 'MAX_ATTEMPTS' debe ser mayor o igual a 1."
        )

    if not settings.allowed_image_url_separator:
        raise ValueError(
            "La variable de entorno 'ALLOWED_IMAGE_URL_SEPARATOR' no puede estar vacía."
        )

    return settings