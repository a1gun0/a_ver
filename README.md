# a_ver

Herramienta de línea de comandos para analizar metadatos en imágenes y documentos, orientada a privacidad y DFIR SUPER básico.
La idea principal es poder simplificar partes del trabajo que son repetitivas y acercar a personas que no manejan
linea de comandos a poder interactuar con la metadata de sus archivos, comprobar si algun archivo fue modificado o incluso
cifrar sus propios archivos, todo en una sola herramienta.


## Características
- Análisis de imágenes (EXIF, formato interno, MIME)
- Análisis de documentos (PDF, DOCX, XLSX, PPTX, TXT)
- Hashes criptográficos
- Timestamps del sistema
- Salida en JSON
- Limpieza de metadatos en imágenes

## Instalacion
obviamente tienen que clonar el repo, funciona en windows/linux/MacOS
una vez clonado con

git clone https://github.com/a1gun0/a_ver.git

una vez dentro del directorio "a_ver" deberian hacer un entorno virtual,
recomiendo python

python3 -m venv venv

source venv/bin/activate

una vez dentro del venv deberian hacer pip3 install -r requirements.txt 
y correr el script por primera vez con el parametro -h para ver el menu de ayuda

$ python3 a_ver.py -h
usage: a_ver.py [-h] [-v] [-b] [-H] [-t] [-m] [-j] ruta_archivo

Analiza metadatos de imágenes y documentos, con opción de limpiar EXIF en imágenes.

positional arguments:
  ruta_archivo   Ruta al archivo a analizar

optional arguments:
  -h, --help     show this help message and exit
  -v, --ver      Analiza metadatos e información DFIR del archivo.
  -b, --borrar   Limpia metadatos de imágenes y genera un archivo *_clean.
  -H, --hashes   Calcula MD5, SHA1 y SHA256.
  -t, --tiempos  Muestra timestamps del sistema de archivos.
  -m, --mime     Muestra tipo MIME y formato detectado.
  -j, --json     Entrega el informe en formato JSON.

## Para cerrar el venv
pueden escribir en la consola "deactivate"
o alternativamente
source venv/bin/deactivate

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
Usted es responsable del uso y no se garantiza la eliminación total de todos los metadatos posibles.
Hay que tener en cuenta que existen herramientas y procedimientos muchisimo mas efectivas para forence digital,
esto es un mero acercamiento de tecnicas simples para un usuario neofito o inicial.
