# PROYECTOIMAGENESIA

Primera base del proyecto para automatización inteligente de generación de imágenes.

## Qué incluye esta primera versión

- configuración central desde variables de entorno
- enums del negocio
- modelo Job
- validación de lógica de negocio
- utilidades básicas
- punto de entrada con prueba local

## Qué no incluye todavía

- lectura real desde Google Sheets
- subida real a Google Drive
- consumo real de Gemini

## Cómo ejecutar

1. Crear entorno virtual
2. Instalar dependencias
3. Copiar `.env.example` a `.env`
4. Ejecutar:

```bash
python -m app.main