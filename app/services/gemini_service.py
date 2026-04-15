import os
from typing import List
from PIL import Image
from google import genai


class GeminiService:
    """
    RESPONSABILIDAD ÚNICA:
    👉 Convertir (imágenes + prompt base) → prompt optimizado
    """

    def __init__(self, api_key: str):
        self.client = genai.Client(api_key=api_key)

        # modelo recomendado para razonamiento multimodal
        self.model = "models/gemini-2.5-flash"

    # -----------------------------
    # OPTIMIZADOR DE PROMPT
    # -----------------------------
    def optimize_prompt(self, image_paths: List[str], prompt: str) -> str:

        images = [Image.open(p) for p in image_paths]

        response = self.client.models.generate_content(
            model=self.model,
            contents=[
                prompt,
                self._system_instruction(),
                *images
            ]
        )

        return self._extract_text(response)

    # -----------------------------
    # SYSTEM PROMPT (IMPORTANTE)
    # -----------------------------
    def _system_instruction(self) -> str:
        return (
            "Eres un experto en fotografía de moda y e-commerce.\n"
            "Tu tarea es transformar el prompt del usuario en un prompt "
            "ultra detallado para generación de imágenes de catálogo profesional.\n"
            "Reglas:\n"
            "- NO explicaciones\n"
            "- SOLO prompt final\n"
            "- estilo: ecommerce, fashion editorial, alta calidad\n"
            "- iluminación: estudio profesional\n"
            "- enfoque: ropa, textura, detalle del producto\n"
            "- salida: un solo párrafo"
        )

    # -----------------------------
    # EXTRACCIÓN ROBUSTA
    # -----------------------------
    def _extract_text(self, response) -> str:

        # 1. forma rápida
        text = getattr(response, "text", None)
        if text:
            return text.strip()

        # 2. fallback seguro
        try:
            parts = response.candidates[0].content.parts
            texts = [p.text for p in parts if getattr(p, "text", None)]

            if texts:
                return "\n".join(texts).strip()

        except Exception:
            pass

        # 3. debug real (clave para producción)
        raise ValueError(f"Gemini no devolvió texto válido: {response}")