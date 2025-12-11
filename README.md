# a_ver

Herramienta de línea de comandos para analizar metadatos en imágenes y documentos, orientada a privacidad y DFIR básico.

## Características
- Análisis de imágenes (EXIF, formato interno, MIME)
- Análisis de documentos (PDF, DOCX, XLSX, PPTX, TXT)
- Hashes criptográficos
- Timestamps del sistema
- Salida en JSON
- Limpieza de metadatos en imágenes

## Requisitos
Python 3.x y `pip3 install -r requirements.txt`

## Instalación
1. Clonar el repositorio
2. Crear entorno virtual (opcional)
3. Instalar dependencias

## Uso
- `python a_ver.py archivo.jpg`
- `python a_ver.py -v archivo.pdf`
- `python a_ver.py -b imagen.png`

## Limitaciones
- No es una herramienta forense profesional
- La limpieza solo aplica a imágenes
- La metadata disponible depende de cada formato

## Aviso legal
El usuario es responsable del uso y no se garantiza la eliminación total de todos los metadatos posibles.
