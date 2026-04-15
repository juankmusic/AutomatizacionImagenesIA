# app/models/job.py

from dataclasses import dataclass, field
from typing import List

from app.models.enums import ApprovalStatus, JobStatus


@dataclass
class Job:
    """
    Representa una solicitud de generación de imagen.
    """

    id: str
    referencia: str
    tipo_prompt: str
    prompt_final: str
    input_urls: str
    resolucion: str
    estado: str
    intentos: int
    output_url: str = ""
    aprobacion: str = ApprovalStatus.PENDING.value
    error: str = ""
    parsed_input_urls: List[str] = field(default_factory=list)

    def can_be_processed(self) -> bool:
        """
        Indica si el trabajo está en un estado que permite procesamiento.
        """
        return self.estado in {
            JobStatus.PENDING.value,
            JobStatus.RETRY.value,
        }