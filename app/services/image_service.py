# app/services/image_service.py


import os
import uuid
import requests
from typing import List


class ImageService:

    def __init__(self, temp_dir: str = "temp"):
        self.temp_dir = temp_dir
        os.makedirs(self.temp_dir, exist_ok=True)

    # ---------------------------
    # 📥 DESCARGA MASIVA ROBUSTA
    # ---------------------------
    def download_images(self, urls: List[str]) -> List[str]:
        local_paths = []

        for url in urls:
            try:
                path = self._download_single(url)
                local_paths.append(path)
            except Exception as e:
                # no rompas todo el job por 1 imagen
                print(f"⚠️ Error descargando {url}: {e}")

        if not local_paths:
            raise RuntimeError("No se pudo descargar ninguna imagen válida")

        return local_paths

    # ---------------------------
    # 📥 DESCARGA INDIVIDUAL
    # ---------------------------
    def _download_single(self, drive_url: str) -> str:

        file_id = self._extract_file_id(drive_url)
        download_url = f"https://drive.google.com/uc?export=download&id={file_id}"

        response = requests.get(download_url, timeout=20)

        if response.status_code != 200:
            raise RuntimeError(f"HTTP {response.status_code} al descargar {drive_url}")

        # VALIDACIÓN SIMPLE (evita HTML de Google Drive)
        content_type = response.headers.get("Content-Type", "")

        if "image" not in content_type:
            raise ValueError(f"Archivo no es imagen válida: {drive_url}")

        file_path = os.path.join(
            self.temp_dir,
            f"{uuid.uuid4().hex}.jpg"
        )

        with open(file_path, "wb") as f:
            f.write(response.content)

        return file_path

    # ---------------------------
    # 🔍 EXTRACCIÓN ID DRIVE
    # ---------------------------
    def _extract_file_id(self, url: str) -> str:

        url = url.strip()

        if not url:
            raise ValueError("URL vacía")

        if "id=" in url:
            return url.split("id=")[-1].split("&")[0]

        if "/file/d/" in url:
            return url.split("/file/d/")[1].split("/")[0]

        if "uc?id=" in url:
            return url.split("uc?id=")[-1].split("&")[0]

        raise ValueError(f"URL de Drive inválida: {url}")

    # ---------------------------
    # 📤 OUTPUT PARA SHEETS
    # ---------------------------
    def build_output_urls(self, paths: List[str]) -> str:
        return "|".join(paths)