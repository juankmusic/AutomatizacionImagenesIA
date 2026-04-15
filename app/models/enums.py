#app/models/enums.py

from enum import Enum

class Resolution(str, Enum):
    """
    Resoluciones permitidas para la imagen de salida.
    """

    RESOLUTION_1K = "1K"
    RESOLUTION_2K = "2K"


class ApprovalStatus(str, Enum):
    """
    Estados permitidos para la aprobación humana.
    """

    PENDING = "pendiente"
    APPROVED = "aprobada"
    REJECTED = "rechazada"


class JobStatus(str, Enum):
    """
    Estados permitidos para el pipeline del proceso.
    """

    PENDING = "PENDIENTE"
    VALIDATING = "VALIDANDO"
    INVALID = "INVALIDO"
    PROCESSING = "PROCESANDO"
    UPLOADING_DRIVE = "SUBIENDO_DRIVE"
    GENERATED = "GENERADA"
    REVIEW_REQUIRED = "REQUIERE_REVISION"
    APPROVED = "APROBADA"
    REJECTED = "RECHAZADA"
    RETRY = "REPROCESAR"
    ERROR = "ERROR"
    CANCELLED = "CANCELADA"
    DONE = "DONE" 


class PromptType(str, Enum):
    """
    Tipos de prompt válidos definidos por el negocio.
    """

    UNDERWEAR_MEDIUM_FRONT = "ropa_interior_plano_medio_frontal"
    UNDERWEAR_MEDIUM_BACK = "ropa_interior_plano_medio_posterior"
    UPPER_FULL_BODY = "prenda_superior_plano_completo"
    UPPER_MEDIUM_FRONT = "prenda_superior_plano_medio_frontal"
    UPPER_MEDIUM_BACK = "prenda_superior_plano_medio_posterior"
    UPPER_CLOSE_UP = "prenda_superior_close_up"
    REPLACE_CLOTHES_OTHER_MODEL = "reemplazo_ropa_otra_modelo"
    REPLACE_TWO_MODELS_SAME_POSE = "reemplazo_dos_modelos_misma_pose"


PROMPT_TYPE_INPUT_RULES: dict[PromptType, int] = {
    PromptType.UNDERWEAR_MEDIUM_FRONT: 2,
    PromptType.UNDERWEAR_MEDIUM_BACK: 2,
    PromptType.UPPER_FULL_BODY: 3,
    PromptType.UPPER_MEDIUM_FRONT: 2,
    PromptType.UPPER_MEDIUM_BACK: 2,
    PromptType.UPPER_CLOSE_UP: 2,
    PromptType.REPLACE_CLOTHES_OTHER_MODEL: 2,
    PromptType.REPLACE_TWO_MODELS_SAME_POSE: 2,
}