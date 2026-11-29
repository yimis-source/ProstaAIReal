"""Admisión de archivos antes de guardar nada (RF-02, RF-03, RF-04) y limpieza de la
cabecera (RF-05).

La imagen puede ser un NIfTI (.nii, .nii.gz) o una serie DICOM en un .zip; la
referencia solo NIfTI. Del NIfTI se comprueba la extensión y también la cabecera:
un .nii con otro contenido se rechaza. El .zip se convierte en memoria a un NIfTI
sin metadatos (`pipeline/dicom.py`), así que del DICOM original no se guarda nada.
"""
import gzip
import io
import struct
import zlib
from dataclasses import dataclass

import nibabel as nib
import numpy as np
from fastapi import UploadFile

_BLOQUE = 1024 * 1024
_GZIP = b"\x1f\x8b"
# Campos de texto libre de la cabecera que pueden traer datos de la persona (RF-05)
CAMPOS_TEXTO = ("descrip", "aux_file", "intent_name", "db_name")

MSG_SIN_ARCHIVO = "Seleccione al menos un archivo de imagen."
MSG_FORMATO = (
    "Formato no admitido. Se aceptan archivos NIfTI (.nii o .nii.gz) o una serie DICOM en .zip."
)
MSG_FORMATO_REFERENCIA = (
    "Formato no admitido. La máscara de referencia debe ser un archivo NIfTI (.nii o .nii.gz)."
)
MSG_DANADO = "El archivo está dañado o no es un NIfTI válido."
MSG_VACIO = "El archivo está vacío."


class ArchivoRechazado(Exception):
    """El archivo no pasa la admisión; el mensaje va tal cual al usuario (422)."""

    def __init__(self, mensaje: str):
        super().__init__(mensaje)
        self.mensaje = mensaje


@dataclass
class NiftiAdmitido:
    extension: str  # ".nii" o ".nii.gz" del archivo que se guarda
    contenido: bytes  # bytes que se guardan antes de limpiar la cabecera
    imagen: nib.Nifti1Image | nib.Nifti2Image
    formato: str = "NIfTI"  # "DICOM" si llegó como .zip
    # Bytes subidos (el .zip en DICOM): es lo que cuenta para los límites de RF-03
    tamano_subido: int = 0

    @property
    def comprimido(self) -> bool:
        return self.extension == ".nii.gz"


def extension_nifti(nombre: str | None, mensaje: str = MSG_FORMATO) -> str:
    bajo = (nombre or "").lower().strip()
    for ext in (".nii.gz", ".nii"):
        if bajo.endswith(ext):
            return ext
    raise ArchivoRechazado(mensaje)


def es_zip(nombre: str | None) -> bool:
    return (nombre or "").lower().strip().endswith(".zip")


def _mb(n_bytes: int) -> int:
    return n_bytes // (1024 * 1024)


async def leer_limitado(archivo: UploadFile, maximo: int) -> bytes:
    """Lee el archivo sin pasar del máximo permitido."""
    partes, total = [], 0
    while bloque := await archivo.read(_BLOQUE):
        total += len(bloque)
        if total > maximo:
            raise ArchivoRechazado(f"El archivo supera el máximo de {_mb(maximo)} MB.")
        partes.append(bloque)
    return b"".join(partes)


def _descomprimir(contenido: bytes, maximo: int) -> bytes:
    if not contenido.startswith(_GZIP):
        raise ArchivoRechazado(MSG_DANADO)
    try:
        with gzip.GzipFile(fileobj=io.BytesIO(contenido)) as gz:
            datos = gz.read(maximo + 1)
    except (OSError, EOFError, zlib.error):
        raise ArchivoRechazado(MSG_DANADO)
    if len(datos) > maximo:
        raise ArchivoRechazado("El archivo descomprimido es demasiado grande.")
    return datos


def _clase_por_cabecera(datos: bytes):
    """Clase de nibabel según sizeof_hdr y la marca mágica (NIfTI-1 o NIfTI-2 en un solo archivo)."""
    if len(datos) < 348:
        raise ArchivoRechazado(MSG_DANADO)
    for orden in ("<", ">"):
        (tamano,) = struct.unpack(orden + "i", datos[:4])
        if tamano == 348 and datos[344:348] == b"n+1\x00":
            return nib.Nifti1Image
        if tamano == 540 and datos[4:8] == b"n+2\x00":
            return nib.Nifti2Image
    raise ArchivoRechazado(MSG_DANADO)


def comprobar_nifti(
    nombre: str | None, contenido: bytes, max_descomprimido: int, mensaje_formato: str = MSG_FORMATO
) -> NiftiAdmitido:
    """Extensión, cabecera y datos legibles; lanza ArchivoRechazado si algo falla."""
    extension = extension_nifti(nombre, mensaje_formato)
    if not contenido:
        raise ArchivoRechazado(MSG_VACIO)
    datos = _descomprimir(contenido, max_descomprimido) if extension == ".nii.gz" else contenido
    clase = _clase_por_cabecera(datos)
    try:
        imagen = clase.from_bytes(datos)
        # Fuerza la lectura de los vóxeles: un archivo truncado falla aquí
        np.asanyarray(imagen.dataobj)
    except Exception:
        raise ArchivoRechazado(MSG_DANADO)
    return NiftiAdmitido(extension, contenido, imagen, tamano_subido=len(contenido))


def comprobar_dicom(contenido: bytes) -> NiftiAdmitido:
    """Lee la serie DICOM del .zip y la convierte a un NIfTI sin metadatos (RF-05).

    Todo pasa en memoria: los cortes se extraen en una carpeta temporal que
    `leer_zip_dicom` borra siempre. Los errores de `DicomInvalido` van tal cual
    al usuario.
    """
    if not contenido:
        raise ArchivoRechazado(MSG_VACIO)
    # SimpleITK solo se importa si llega un .zip
    from prosta_ai.pipeline.dicom import DicomInvalido, dicom_a_nifti_limpio, leer_zip_dicom

    try:
        nii = dicom_a_nifti_limpio(leer_zip_dicom(contenido))
    except DicomInvalido as exc:
        raise ArchivoRechazado(exc.message)
    imagen = nib.Nifti1Image.from_bytes(gzip.decompress(nii))
    return NiftiAdmitido(".nii.gz", nii, imagen, formato="DICOM", tamano_subido=len(contenido))


def comprobar_imagen(nombre: str | None, contenido: bytes, max_descomprimido: int) -> NiftiAdmitido:
    """La imagen del estudio: NIfTI o una serie DICOM en .zip."""
    if es_zip(nombre):
        return comprobar_dicom(contenido)
    return comprobar_nifti(nombre, contenido, max_descomprimido)


def comprobar_referencia(nombre: str | None, contenido: bytes, max_descomprimido: int) -> NiftiAdmitido:
    """La máscara de referencia sigue siendo solo NIfTI."""
    return comprobar_nifti(nombre, contenido, max_descomprimido, MSG_FORMATO_REFERENCIA)


def limpiar_cabecera(imagen) -> None:
    """RF-05: vacía los campos de texto libre y quita las extensiones de la cabecera."""
    cabecera = imagen.header
    for campo in CAMPOS_TEXTO:
        if campo in cabecera:
            cabecera[campo] = b""
    cabecera.extensions.clear()


def a_bytes(imagen, comprimido: bool) -> bytes:
    """Serializa el NIfTI; mtime=0 para que el mismo volumen dé el mismo SHA-256."""
    datos = imagen.to_bytes()
    return gzip.compress(datos, mtime=0) if comprimido else datos
