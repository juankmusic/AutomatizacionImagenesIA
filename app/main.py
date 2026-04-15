# app/main.py

from app.config import load_settings
from app.logger import setup_logger
from app.models.job import JobStatus
from app.services.sheets_service import SheetsService
from app.services.validation_service import ValidationService
from app.utils.file_utils import ensure_directory_exists


def main() -> None:
    settings = load_settings()
    logger = setup_logger(settings.log_level)

    ensure_directory_exists(settings.temp_dir)

    logger.info(
        "Iniciando aplicación %s en entorno %s.",
        settings.app_name,
        settings.app_env,
    )

    sheets_service = SheetsService(
        service_account_file=settings.google_service_account_file,
        spreadsheet_id=settings.sheet_id,
        sheet_name=settings.sheet_name,
        sheet_range=settings.sheet_range,
    )

    validation_service = ValidationService(
        max_attempts=settings.max_attempts,
        url_separator=settings.allowed_image_url_separator,
    )

    jobs_with_row = sheets_service.get_processable_jobs_with_row_number()

    if not jobs_with_row:
        logger.info("No se encontraron trabajos en estado procesable.")
        return

    logger.info("Se encontraron %s trabajo(s).", len(jobs_with_row))

    # =========================
    # IMPORTS (SERVICIOS IA)
    # =========================
    from app.services.image_service import ImageService
    from app.services.gemini_service import GeminiService
    from app.services.image_generator_service import ImageGeneratorService

    image_service = ImageService(settings.temp_dir)
    gemini_service = GeminiService(settings.google_api_key)
    image_generator = ImageGeneratorService(settings.google_api_key)

    # =========================
    # LOOP PRINCIPAL
    # =========================
    for row_number, job in jobs_with_row:

        logger.info(
            "Validando trabajo id=%s | referencia=%s | fila=%s",
            job.id,
            job.referencia,
            row_number,
        )

        try:
            sheets_service.update_row_status(
                row_number,
                JobStatus.VALIDATING.value
            )

            validation_result = validation_service.validate_job(job)

            if not validation_result.is_valid:
                sheets_service.update_row_result(
                    row_number=row_number,
                    estado=JobStatus.INVALID.value,
                    output_url="",
                    error=validation_result.error_message,
                )

                logger.error(
                    "Trabajo inválido id=%s | error=%s",
                    job.id,
                    validation_result.error_message,
                )
                continue

            # =========================
            # IA PIPELINE
            # =========================
            logger.info("Iniciando IA job id=%s", job.id)

            sheets_service.update_row_status(
                row_number,
                JobStatus.PROCESSING.value
            )

            # 1. descargar imágenes
            local_images = image_service.download_images(
                job.parsed_input_urls
            )

            # 2. OPTIMIZAR PROMPT (GEMINI)
            optimized_prompt = gemini_service.optimize_prompt(
                image_paths=local_images,
                prompt=job.prompt_final
            )

            # 3. GENERAR IMAGEN FINAL (IMAGEN MODEL)
            generated_images = image_generator.generate_images(
                optimized_prompt
            )

            # 4. OUTPUT
            output_urls = image_service.build_output_urls(
                generated_images
            )

            # 5. GUARDAR RESULTADO
            sheets_service.update_row_full_result(
                row_number=row_number,
                estado=JobStatus.DONE.value,
                output_url=output_urls,
                error=""
            )

            logger.info(
                "✅ Job completado id=%s | outputs=%s",
                job.id,
                output_urls
            )

        except Exception as error:

            sheets_service.update_row_status_and_error(
                row_number=row_number,
                estado=JobStatus.ERROR.value,
                error=str(error),
            )

            logger.exception(
                "❌ Error procesando job id=%s",
                job.id,
            )


if __name__ == "__main__":
    main()