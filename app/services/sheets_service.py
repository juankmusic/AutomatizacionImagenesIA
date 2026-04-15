from google.oauth2.service_account import Credentials
from googleapiclient.discovery import build

from app.models.job import Job


class SheetsService:
    """
    Servicio responsable de leer y actualizar información en Google Sheets.
    """

    def __init__(
        self,
        service_account_file: str,
        spreadsheet_id: str,
        sheet_name: str,
        sheet_range: str,
    ) -> None:
        self.service_account_file = service_account_file
        self.spreadsheet_id = spreadsheet_id
        self.sheet_name = sheet_name
        self.sheet_range = sheet_range
        self.scopes = ["https://www.googleapis.com/auth/spreadsheets"]
        self.service = self._build_service()

    def _build_service(self):
        """
        Construye el cliente autenticado de Google Sheets.
        """
        credentials = Credentials.from_service_account_file(
            self.service_account_file,
            scopes=self.scopes,
        )

        return build("sheets", "v4", credentials=credentials)

    def _get_full_range(self) -> str:
        """
        Construye el rango completo a consultar dentro de la pestaña.
        """
        return f"{self.sheet_name}!{self.sheet_range}"

    def read_rows(self) -> list[list[str]]:
        """
        Lee todas las filas del rango configurado.
        La primera fila se asume como encabezado.
        """
        response = (
            self.service.spreadsheets()
            .values()
            .get(
                spreadsheetId=self.spreadsheet_id,
                range=self._get_full_range(),
            )
            .execute()
        )

        return response.get("values", [])

    def get_jobs_with_row_number(self) -> list[tuple[int, Job]]:
        """
        Retorna los trabajos junto con su número real de fila en Google Sheets.
        """
        rows = self.read_rows()

        if not rows:
            return []

        header = rows[0]
        data_rows = rows[1:]

        jobs_with_row: list[tuple[int, Job]] = []

        for index, row in enumerate(data_rows, start=2):
            row_dict = self._map_row_to_dict(header=header, row=row)
            job = self._build_job_from_row_dict(row_dict)
            jobs_with_row.append((index, job))

        return jobs_with_row

    def get_processable_jobs_with_row_number(self) -> list[tuple[int, Job]]:
        """
        Retorna únicamente los trabajos procesables junto con su número de fila.
        """
        jobs_with_row = self.get_jobs_with_row_number()

        return [
            (row_number, job)
            for row_number, job in jobs_with_row
            if job.can_be_processed()
        ]

    def _map_row_to_dict(self, header: list[str], row: list[str]) -> dict[str, str]:
        """
        Convierte una fila en un diccionario usando el encabezado.
        Si la fila tiene menos columnas, completa con texto vacío.
        """
        normalized_row = list(row)

        if len(normalized_row) < len(header):
            missing_columns = len(header) - len(normalized_row)
            normalized_row.extend([""] * missing_columns)

        return {
            str(column_name).strip(): str(column_value).strip()
            for column_name, column_value in zip(header, normalized_row)
        }

    def _build_job_from_row_dict(self, row_dict: dict[str, str]) -> Job:

        raw_urls = row_dict.get("input_urls", "")

        parsed_urls = [
            url.strip()
            for url in raw_urls.split("|")
            if url.strip()
        ]

        raw_attempts = row_dict.get("intentos", "0").strip()

        try:
            intentos = int(raw_attempts) if raw_attempts else 0
        except ValueError:
            intentos = -1

        return Job(
            id=row_dict.get("id", ""),
            referencia=row_dict.get("referencia", ""),
            tipo_prompt=row_dict.get("tipo_prompt", ""),
            prompt_final=row_dict.get("prompt_final", ""),
            input_urls=raw_urls,
            resolucion=row_dict.get("resolucion", ""),
            estado=row_dict.get("estado", ""),
            intentos=intentos,
            output_url=row_dict.get("output_url", ""),
            aprobacion=row_dict.get("aprobacion", ""),
            error=row_dict.get("error", ""),
            parsed_input_urls=parsed_urls,  # 🔥 AQUÍ
        )

    def update_row_status(self, row_number: int, estado: str) -> None:
        """
        Actualiza únicamente la columna estado.
        Columna G.
        """
        body = {
            "values": [[estado]],
        }

        (
            self.service.spreadsheets()
            .values()
            .update(
                spreadsheetId=self.spreadsheet_id,
                range=f"{self.sheet_name}!G{row_number}",
                valueInputOption="RAW",
                body=body,
            )
            .execute()
        )

    def update_row_error(self, row_number: int, error: str) -> None:
        """
        Actualiza únicamente la columna error.
        Columna K.
        """
        body = {
            "values": [[error]],
        }

        (
            self.service.spreadsheets()
            .values()
            .update(
                spreadsheetId=self.spreadsheet_id,
                range=f"{self.sheet_name}!K{row_number}",
                valueInputOption="RAW",
                body=body,
            )
            .execute()
        )

    def update_row_status_and_error(
        self,
        row_number: int,
        estado: str,
        error: str,
    ) -> None:
        """
        Actualiza estado y error en una misma operación.
        G = estado
        K = error
        """
        body = {
            "valueInputOption": "RAW",
            "data": [
                {
                    "range": f"{self.sheet_name}!G{row_number}",
                    "values": [[estado]],
                },
                {
                    "range": f"{self.sheet_name}!K{row_number}",
                    "values": [[error]],
                },
            ],
        }

        (
            self.service.spreadsheets()
            .values()
            .batchUpdate(
                spreadsheetId=self.spreadsheet_id,
                body=body,
            )
            .execute()
        )

    def update_row_result(
        self,
        row_number: int,
        estado: str,
        output_url: str,
        error: str,
    ) -> None:

        body = {
            "valueInputOption": "RAW",
            "data": [
                {
                    "range": f"{self.sheet_name}!G{row_number}",
                    "values": [[estado]],
                },
                {
                    "range": f"{self.sheet_name}!J{row_number}",
                    "values": [[output_url]],
                },
                {
                    "range": f"{self.sheet_name}!K{row_number}",
                    "values": [[error]],
                },
            ],
        }

        (
            self.service.spreadsheets()
            .values()
            .batchUpdate(
                spreadsheetId=self.spreadsheet_id,
                body=body,
            )
            .execute()
        )


    # 🔥 OPCIONAL (puedes dejar solo uno de los dos)
    def update_row_full_result(
        self,
        row_number: int,
        estado: str,
        output_url: str,
        error: str,
    ) -> None:

        self.update_row_result(row_number, estado, output_url, error)