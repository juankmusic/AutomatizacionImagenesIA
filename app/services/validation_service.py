from dataclasses import dataclass
from typing import Optional

from app.models.enums import (
    ApprovalStatus,
    JobStatus,
    PROMPT_TYPE_INPUT_RULES,
    PromptType,
    Resolution,
)
from app.models.job import Job
from app.utils.parser_utils import split_input_urls


@dataclass
class ValidationResult:
    """
    Resultado de una validación de negocio.
    """

    is_valid: bool
    error_message: str = ""


class ValidationService:
    """
    Valida la lógica del negocio antes de procesar un trabajo.
    """

    def __init__(self, max_attempts: int, url_separator: str) -> None:
        self.max_attempts = max_attempts
        self.url_separator = url_separator

    def validate_job(self, job: Job) -> ValidationResult:
        """
        Ejecuta todas las validaciones necesarias sobre un trabajo.
        """
        basic_error = self._validate_basic_fields(job)
        if basic_error is not None:
            return ValidationResult(is_valid=False, error_message=basic_error)

        prompt_type_error = self._validate_prompt_type(job)
        if prompt_type_error is not None:
            return ValidationResult(is_valid=False, error_message=prompt_type_error)

        resolution_error = self._validate_resolution(job)
        if resolution_error is not None:
            return ValidationResult(is_valid=False, error_message=resolution_error)

        status_error = self._validate_status(job)
        if status_error is not None:
            return ValidationResult(is_valid=False, error_message=status_error)

        attempts_error = self._validate_attempts(job)
        if attempts_error is not None:
            return ValidationResult(is_valid=False, error_message=attempts_error)

        approval_error = self._validate_approval(job)
        if approval_error is not None:
            return ValidationResult(is_valid=False, error_message=approval_error)

        input_urls_error = self._validate_input_urls(job)
        if input_urls_error is not None:
            return ValidationResult(is_valid=False, error_message=input_urls_error)

        return ValidationResult(is_valid=True)

    def _validate_basic_fields(self, job: Job) -> Optional[str]:
        """
        Valida campos mínimos obligatorios.
        """
        if not job.id.strip():
            return "El campo 'id' es obligatorio."

        if not job.referencia.strip():
            return "El campo 'referencia' es obligatorio."

        if not job.prompt_final.strip():
            return "El campo 'prompt_final' es obligatorio."

        return None

    def _validate_prompt_type(self, job: Job) -> Optional[str]:
        """
        Valida que el tipo de prompt exista en la matriz del negocio.
        """
        valid_prompt_types = {prompt_type.value for prompt_type in PromptType}
        if job.tipo_prompt not in valid_prompt_types:
            return (
                "El campo 'tipo_prompt' no es válido. "
                f"Valor recibido: '{job.tipo_prompt}'."
            )

        return None

    def _validate_resolution(self, job: Job) -> Optional[str]:
        """
        Valida que la resolución sea una de las permitidas.
        """
        valid_resolutions = {resolution.value for resolution in Resolution}
        if job.resolucion not in valid_resolutions:
            return (
                "El campo 'resolucion' no es válido. "
                f"Valor recibido: '{job.resolucion}'."
            )

        return None

    def _validate_status(self, job: Job) -> Optional[str]:
        """
        Valida que el estado sea uno de los permitidos y procesables.
        """
        valid_statuses = {status.value for status in JobStatus}
        if job.estado not in valid_statuses:
            return (
                "El campo 'estado' no es válido. "
                f"Valor recibido: '{job.estado}'."
            )

        if not job.can_be_processed():
            return (
                "El trabajo no está en un estado procesable. "
                f"Estado actual: '{job.estado}'."
            )

        return None

    def _validate_attempts(self, job: Job) -> Optional[str]:
        """
        Valida el número de intentos.
        """
        if job.intentos < 0:
            return "El campo 'intentos' no puede ser negativo."

        if job.intentos >= self.max_attempts:
            return (
                "El trabajo alcanzó el número máximo de intentos permitidos. "
                f"Intentos actuales: {job.intentos}. "
                f"Máximo permitido: {self.max_attempts}."
            )

        return None

    def _validate_approval(self, job: Job) -> Optional[str]:
        """
        Valida que el estado de aprobación humana sea válido.
        """
        valid_approval_statuses = {status.value for status in ApprovalStatus}
        if job.aprobacion not in valid_approval_statuses:
            return (
                "El campo 'aprobacion' no es válido. "
                f"Valor recibido: '{job.aprobacion}'."
            )

        return None

    def _validate_input_urls(self, job: Job) -> Optional[str]:
        """
        Valida la cantidad de imágenes según el tipo de prompt.
        """
        parsed_urls = split_input_urls(job.input_urls, self.url_separator)
        job.parsed_input_urls = parsed_urls

        if not parsed_urls:
            return "El campo 'input_urls' no contiene URLs válidas."

        prompt_type = PromptType(job.tipo_prompt)
        expected_count = PROMPT_TYPE_INPUT_RULES[prompt_type]
        received_count = len(parsed_urls)

        if received_count != expected_count:
            return (
                f"El tipo_prompt '{job.tipo_prompt}' requiere "
                f"{expected_count} imagen(es) y se recibieron {received_count}."
            )

        return None