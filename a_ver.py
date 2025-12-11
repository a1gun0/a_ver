#!/usr/bin/env python3
"""
Herramienta de análisis y limpieza básica de metadatos.
"""

import argparse
import hashlib
import json
import mimetypes
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, Optional, Tuple

from PIL import Image, ExifTags
from pypdf import PdfReader
from docx import Document
from pptx import Presentation
from openpyxl import load_workbook

IMAGENES = {"jpg", "jpeg", "png", "webp"}
DOCUMENTOS = {"pdf", "docx", "xlsx", "pptx", "txt"}
SENSIBLES = {
    "GPSInfo",
    "GPSLatitude",
    "GPSLongitude",
    "Make",
    "Model",
    "DateTimeOriginal",
    "DateTimeDigitized",
    "DateTime",
}


def tamano_legible(tamano: int) -> str:
    unidades = ["B", "KB", "MB", "GB", "TB"]
    peso = float(tamano)
    for unidad in unidades:
        if peso < 1024 or unidad == unidades[-1]:
            return f"{peso:.2f} {unidad}"
        peso /= 1024
    return f"{tamano} B"


def calcular_hashes(ruta: Path) -> Dict[str, str]:
    hashes = {
        "md5": hashlib.md5(),
        "sha1": hashlib.sha1(),
        "sha256": hashlib.sha256(),
    }
    with ruta.open("rb") as archivo:
        for bloque in iter(lambda: archivo.read(8192), b""):
            for h in hashes.values():
                h.update(bloque)
    return {nombre: h.hexdigest() for nombre, h in hashes.items()}


def obtener_timestamps(ruta: Path) -> Dict[str, str]:
    info = ruta.stat()
    return {
        "creacion": datetime.fromtimestamp(info.st_ctime).isoformat(),
        "modificacion": datetime.fromtimestamp(info.st_mtime).isoformat(),
        "ultimo_acceso": datetime.fromtimestamp(info.st_atime).isoformat(),
    }


def adivinar_mime(ruta: Path) -> Optional[str]:
    mime, _ = mimetypes.guess_type(str(ruta))
    return mime


def exif_a_diccionario(exif: Dict[int, Any]) -> Dict[str, Any]:
    resultado: Dict[str, Any] = {}
    for etiqueta_id, valor in exif.items():
        nombre = ExifTags.TAGS.get(etiqueta_id, str(etiqueta_id))
        prefijo = ""
        if nombre in SENSIBLES:
            prefijo = "[SENSIBLE] "
        try:
            if isinstance(valor, bytes):
                valor = valor.decode(errors="replace")
        except Exception:
            pass
        resultado[f"{prefijo}{nombre}"] = valor
    return resultado


def analizar_imagen(ruta: Path) -> Dict[str, Any]:
    datos: Dict[str, Any] = {}
    try:
        with Image.open(ruta) as img:
            datos["formato"] = img.format
            datos["modo"] = img.mode
            datos["tamanio"] = {"ancho": img.width, "alto": img.height}
            exif = img.getexif()
            if exif:
                datos["exif"] = exif_a_diccionario(dict(exif))
            else:
                datos["exif"] = {}
    except Exception as error:
        datos["error"] = f"No se pudo analizar la imagen: {error}"
    return datos


def analizar_pdf(ruta: Path) -> Dict[str, Any]:
    datos: Dict[str, Any] = {}
    try:
        lector = PdfReader(str(ruta))
        meta = lector.metadata or {}
        datos["metadata"] = {
            "autor": getattr(meta, "author", None),
            "titulo": getattr(meta, "title", None),
            "productor": getattr(meta, "producer", None),
            "creado": getattr(meta, "creation_date", None),
            "modificado": getattr(meta, "mod_date", None),
        }
    except Exception as error:
        datos["error"] = f"No se pudo leer metadata PDF: {error}"
    return datos


def analizar_docx(ruta: Path) -> Dict[str, Any]:
    datos: Dict[str, Any] = {}
    try:
        doc = Document(str(ruta))
        props = doc.core_properties
        datos["metadata"] = {
            "autor": props.author,
            "titulo": props.title,
            "creado": props.created.isoformat() if props.created else None,
            "modificado": props.modified.isoformat() if props.modified else None,
            "ultima_impresion": props.last_printed.isoformat() if props.last_printed else None,
        }
    except Exception as error:
        datos["error"] = f"No se pudo leer metadata DOCX: {error}"
    return datos


def analizar_xlsx(ruta: Path) -> Dict[str, Any]:
    datos: Dict[str, Any] = {}
    try:
        wb = load_workbook(filename=str(ruta), read_only=True, data_only=True)
        props = wb.properties
        datos["metadata"] = {
            "autor": props.creator,
            "ultima_modificacion_por": props.last_modified_by,
            "creado": props.created.isoformat() if props.created else None,
            "modificado": props.modified.isoformat() if props.modified else None,
        }
    except Exception as error:
        datos["error"] = f"No se pudo leer metadata XLSX: {error}"
    return datos


def analizar_pptx(ruta: Path) -> Dict[str, Any]:
    datos: Dict[str, Any] = {}
    try:
        prs = Presentation(str(ruta))
        props = prs.core_properties
        datos["metadata"] = {
            "autor": props.author,
            "titulo": props.title,
            "creado": props.created.isoformat() if props.created else None,
            "modificado": props.modified.isoformat() if props.modified else None,
            "ultima_impresion": props.last_printed.isoformat() if props.last_printed else None,
        }
    except Exception as error:
        datos["error"] = f"No se pudo leer metadata PPTX: {error}"
    return datos


def conclusion_dfir(fecha_exif: Optional[str], timestamps: Optional[Dict[str, str]]) -> Optional[str]:
    if not fecha_exif or not timestamps:
        return None
    try:
        fecha_archivo = datetime.fromisoformat(timestamps["modificacion"])
    except Exception:
        return None
    try:
        fecha_exif_dt = datetime.strptime(fecha_exif, "%Y:%m:%d %H:%M:%S")
    except Exception:
        return None
    delta = abs((fecha_archivo - fecha_exif_dt).total_seconds())
    if delta < 3600:
        return "Las fechas EXIF y del sistema de archivos son consistentes (±1 hora)."
    if fecha_exif_dt < fecha_archivo:
        return "La fecha EXIF es anterior a la fecha de modificación del sistema de archivos."
    return "La fecha EXIF es posterior a la fecha de modificación del sistema de archivos."


def analizar_archivo(ruta: Path, args: argparse.Namespace) -> Dict[str, Any]:
    resultado: Dict[str, Any] = {}
    ruta_abs = ruta.resolve()
    extension = ruta.suffix.lower().lstrip(".")

    resultado["ruta_absoluta"] = str(ruta_abs)
    resultado["tamano_bytes"] = ruta.stat().st_size
    resultado["tamano_legible"] = tamano_legible(resultado["tamano_bytes"])
    resultado["extension"] = extension
    resultado["mime_estimado"] = adivinar_mime(ruta)

    tipo = None
    if extension in IMAGENES:
        tipo = "imagen"
    elif extension in DOCUMENTOS:
        tipo = "documento"
    resultado["tipo_detectado"] = tipo or "desconocido"

    if args.hashes:
        resultado["hashes"] = calcular_hashes(ruta)
    if args.tiempos:
        resultado["timestamps"] = obtener_timestamps(ruta)

    if tipo == "imagen":
        datos_imagen = analizar_imagen(ruta)
        resultado["analisis_imagen"] = datos_imagen
        exif = datos_imagen.get("exif", {}) if isinstance(datos_imagen, dict) else {}
        fecha_exif = None
        for clave in ("DateTimeOriginal", "DateTimeDigitized", "DateTime"):
            if clave in exif:
                fecha_exif = exif.get(clave)
                break
            sens = f"[SENSIBLE] {clave}"
            if sens in exif:
                fecha_exif = exif.get(sens)
                break
        resultado["conclusion_dfir"] = conclusion_dfir(fecha_exif, resultado.get("timestamps"))
    elif tipo == "documento":
        if extension == "pdf":
            resultado["analisis_documento"] = analizar_pdf(ruta)
        elif extension == "docx":
            resultado["analisis_documento"] = analizar_docx(ruta)
        elif extension == "xlsx":
            resultado["analisis_documento"] = analizar_xlsx(ruta)
        elif extension == "pptx":
            resultado["analisis_documento"] = analizar_pptx(ruta)
        else:
            resultado["analisis_documento"] = {"detalle": "Análisis genérico para TXT"}
    else:
        resultado["nota"] = "Tipo no soportado, se entrega solo análisis genérico."

    return resultado


def limpiar_imagen(ruta: Path) -> Tuple[bool, str, Optional[Path]]:
    extension = ruta.suffix.lower().lstrip(".")
    if extension not in IMAGENES:
        return False, "La limpieza solo aplica a imágenes compatibles.", None

    salida = ruta.with_name(f"{ruta.stem}_clean{ruta.suffix}")
    try:
        with Image.open(ruta) as img:
            datos = list(img.getdata())
            img_sin_exif = Image.new(img.mode, img.size)
            img_sin_exif.putdata(datos)
            img_sin_exif.save(salida)
        return True, f"Archivo limpio generado: {salida}", salida
    except Exception as error:
        mensaje_error = "No se pudo generar el archivo limpio."
        return False, f"{mensaje_error} Detalle: {error}", None


def imprimir_resultado(resultados: Dict[str, Any], json_output: bool) -> None:
    if json_output:
        print(json.dumps(resultados, ensure_ascii=False, indent=2))
        return

    for clave, valor in resultados.items():
        if isinstance(valor, dict):
            print(f"{clave}:")
            for sub_clave, sub_valor in valor.items():
                print(f"  {sub_clave}: {sub_valor}")
        else:
            print(f"{clave}: {valor}")


def parsear_argumentos() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description=(
            "Analiza metadatos de imágenes y documentos, con opción de limpiar EXIF en imágenes."
        )
    )
    parser.add_argument("ruta_archivo", help="Ruta al archivo a analizar")
    parser.add_argument("-v", "--ver", action="store_true", help="Analiza metadatos e información DFIR del archivo.")
    parser.add_argument("-b", "--borrar", action="store_true", help="Limpia metadatos de imágenes y genera un archivo *_clean.")
    parser.add_argument("-H", "--hashes", action="store_true", help="Calcula MD5, SHA1 y SHA256.")
    parser.add_argument("-t", "--tiempos", action="store_true", help="Muestra timestamps del sistema de archivos.")
    parser.add_argument("-m", "--mime", action="store_true", help="Muestra tipo MIME y formato detectado.")
    parser.add_argument("-j", "--json", action="store_true", help="Entrega el informe en formato JSON.")
    return parser.parse_args()


def main() -> None:
    args = parsear_argumentos()
    ruta = Path(args.ruta_archivo)

    if not ruta.exists():
        print("Error: el archivo no existe")
        raise SystemExit(1)

    if not args.ver and not args.borrar:
        args.ver = True

    salida: Dict[str, Any] = {}

    if args.ver:
        analisis = analizar_archivo(ruta, args)
        if not args.mime and "mime_estimado" in analisis:
            # Si no se solicitó explícitamente, se mantiene pero sin detalle adicional
            pass
        salida.update(analisis)

    if args.borrar:
        exito, mensaje, ruta_salida = limpiar_imagen(ruta)
        salida["limpieza"] = {"exito": exito, "mensaje": mensaje, "archivo_salida": str(ruta_salida) if ruta_salida else None}

    imprimir_resultado(salida, args.json)


if __name__ == "__main__":
    main()
