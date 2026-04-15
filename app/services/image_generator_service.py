import os
import uuid
from google import genai


class ImageGeneratorService:

    def __init__(self, api_key: str, output_dir: str = "temp/generated"):
        self.client = genai.Client(api_key=api_key)
        self.output_dir = output_dir

        os.makedirs(self.output_dir, exist_ok=True)

        self.model = "models/imagen-4.0-generate-001"

    def generate_images(self, prompt: str) -> list[str]:

        response = self.client.models.generate_content(
            model=self.model,
            contents=prompt
        )

        if not response or not response.candidates:
            raise ValueError("Imagen model no respondió")

        results = []

        try:
            parts = response.candidates[0].content.parts

            for part in parts:
                inline = getattr(part, "inline_data", None)
                if inline and getattr(inline, "data", None):
                    results.append(self._save(inline.data))

        except Exception as e:
            raise ValueError(f"Error leyendo respuesta imagen: {e}")

        if not results:
            raise ValueError("No se generaron imágenes")

        return results

    def _save(self, data: bytes) -> str:
        path = os.path.join(self.output_dir, f"{uuid.uuid4().hex}.png")

        with open(path, "wb") as f:
            f.write(data)

        return path