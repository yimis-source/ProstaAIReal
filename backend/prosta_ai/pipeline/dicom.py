"""Lectura de una serie DICOM en .zip y conversión a NIfTI sin metadatos (RF-02, RF-03, RF-05).

Flujo: el .zip se descomprime en una carpeta temporal que se borra al terminar,
SimpleITK lee la serie y se valida (una sola serie, 3D, cortes suficientes,
orientación axial). Del resultado solo se conserva la geometría y los vóxeles:
el NIfTI que se guarda no lleva ningún dato de los tags DICOM, así que no queda
nada que identifique a la persona.

Uso académico y experimental; no es un dispositivo médico.
"""
from __future__ import annotations

import gzip
import io
import tempfile
import zipfile
from pathlib import Path, PurePosixPath

import nibabel as nib
import numpy as np
import SimpleITK as sitk

from .errors import StageError
from .stages import CONTROL_CALIDAD
from .validators import MIN_SIDE, MIN_SLICES

MAX_ARCHIVOS_ZIP = 2000
MAX_BYTES_DESCOMPRIMIDOS = 1024**3  # 1 GiB, contra archivos .zip que explotan al descomprimirse
MIN_COSENO_AXIAL = 0.8  # la normal de los cortes debe ir casi por el eje cabeza-pies


class DicomInvalido(StageError):
    """El .zip o la serie DICOM no se pueden usar. `message` va en español para mostrarlo."""

    def __init__(self, message: str):
        super().__init__(CONTROL_CALIDAD, message)


# ------------------------------------------------------------------ zip

def _nombre_seguro(nombre: str) -> PurePosixPath:
    """Valida la ruta de un miembro del .zip (contra zip slip)."""
    ruta = nombre.replace("\\", "/")
    p = PurePosixPath(ruta)
    if ruta.startswith("/") or (len(ruta) > 1 and ruta[1] == ":"):
        raise DicomInvalido("El archivo .zip contiene rutas no permitidas.")
    if ".." in p.parts:
        raise DicomInvalido("El archivo .zip contiene rutas no permitidas.")
    return p


def _es_dicom(path: Path) -> bool:
    """Un DICOM Part 10 tiene 128 bytes de preámbulo y luego «DICM»."""
    try:
        with open(path, "rb") as f:
            f.seek(128)
            return f.read(4) == b"DICM"
    except OSError:
        return False


def _extraer(origen: bytes | str | Path, destino: Path) -> list[Path]:
    """Extrae el .zip en `destino` con nombres propios y devuelve solo los DICOM."""
    fuente = io.BytesIO(origen) if isinstance(origen, (bytes, bytearray)) else str(origen)
    try:
        with zipfile.ZipFile(fuente) as zf:
            miembros = [m for m in zf.infolist() if not m.is_dir()]
            for m in miembros:
                _nombre_seguro(m.filename)
            if len(miembros) > MAX_ARCHIVOS_ZIP:
                raise DicomInvalido(f"El archivo .zip tiene más de {MAX_ARCHIVOS_ZIP} archivos.")
            if sum(m.file_size for m in miembros) > MAX_BYTES_DESCOMPRIMIDOS:
                raise DicomInvalido("El archivo .zip es demasiado grande al descomprimirse.")
            extraidos: list[Path] = []
            total = 0
            for i, m in enumerate(miembros):
                partes = _nombre_seguro(m.filename).parts
                if "__MACOSX" in partes or partes[-1].startswith("."):
                    continue
                # nombre propio: ninguna ruta del .zip llega al disco
                objetivo = destino / f"{i:05d}.dcm"
                with zf.open(m) as src, open(objetivo, "wb") as dst:
                    while bloque := src.read(1024 * 1024):
                        total += len(bloque)  # el tamaño declarado en el .zip puede mentir
                        if total > MAX_BYTES_DESCOMPRIMIDOS:
                            raise DicomInvalido("El archivo .zip es demasiado grande al descomprimirse.")
                        dst.write(bloque)
                extraidos.append(objetivo)
    except zipfile.BadZipFile as exc:
        raise DicomInvalido("El archivo no es un .zip válido o está dañado.") from exc
    except (OSError, EOFError) as exc:
        raise DicomInvalido("No se pudo descomprimir el archivo .zip.") from exc
    return [p for p in extraidos if _es_dicom(p)]


# ---------------------------------------------------------------- lectura

def _validar(imagen: sitk.Image) -> None:
    if imagen.GetDimension() != 3:
        raise DicomInvalido("La serie DICOM no forma un volumen 3D.")
    if imagen.GetNumberOfComponentsPerPixel() != 1:
        raise DicomInvalido("La serie DICOM no es de un solo canal en escala de grises.")
    x, y, z = imagen.GetSize()
    if z < MIN_SLICES:
        raise DicomInvalido(f"La serie DICOM tiene {z} cortes; se necesitan al menos {MIN_SLICES}.")
    if x < MIN_SIDE or y < MIN_SIDE:
        raise DicomInvalido(f"Los cortes miden {x}x{y} vóxeles; se necesitan al menos {MIN_SIDE}x{MIN_SIDE}.")
    normal = np.array(imagen.GetDirection(), dtype=float).reshape(3, 3)[:, 2]
    if abs(normal[2]) < MIN_COSENO_AXIAL:
        raise DicomInvalido("La serie DICOM no es axial; se necesita una serie axial T2.")


def leer_zip_dicom(origen: bytes | str | Path) -> sitk.Image:
    """Lee un .zip con UNA serie DICOM axial y la devuelve como imagen 3D de SimpleITK.

    `origen` son los bytes del .zip o su ruta. Ignora los archivos que no son
    DICOM. Lanza `DicomInvalido` (un `StageError` de «control de calidad») si el
    .zip es peligroso, demasiado grande, no tiene DICOM, tiene varias series o
    la serie no sirve. Los archivos temporales se borran siempre.
    """
    with tempfile.TemporaryDirectory(prefix="prosta_dicom_") as tmp:
        carpeta = Path(tmp)
        dicoms = _extraer(origen, carpeta)
        if not dicoms:
            raise DicomInvalido("El archivo .zip no contiene archivos DICOM.")
        try:
            series = sitk.ImageSeriesReader.GetGDCMSeriesIDs(str(carpeta))
        except RuntimeError as exc:
            raise DicomInvalido("No se pudieron leer los archivos DICOM del .zip.") from exc
        if len(series) == 0:
            raise DicomInvalido("El archivo .zip no contiene una serie DICOM legible.")
        if len(series) > 1:
            raise DicomInvalido(
                f"El archivo .zip contiene {len(series)} series DICOM; debe contener una sola serie axial T2."
            )
        try:
            # GDCM ordena los cortes por su posición en el espacio (ImagePositionPatient
            # sobre la normal de los cortes), no por el nombre ni por el orden en el .zip
            nombres = sitk.ImageSeriesReader.GetGDCMSeriesFileNames(str(carpeta), series[0])
            reader = sitk.ImageSeriesReader()
            reader.SetFileNames(nombres)
            imagen = reader.Execute()
        except RuntimeError as exc:
            raise DicomInvalido("No se pudo reconstruir el volumen a partir de los cortes DICOM.") from exc
    _validar(imagen)
    return imagen


# ---------------------------------------------------------- conversión

def imagen_a_volumen(imagen: sitk.Image) -> tuple[np.ndarray, np.ndarray]:
    """Datos (x, y, z) y afín RAS+ de una imagen de SimpleITK (que trabaja en LPS)."""
    datos = np.ascontiguousarray(sitk.GetArrayFromImage(imagen).transpose(2, 1, 0))
    direccion = np.array(imagen.GetDirection(), dtype=float).reshape(3, 3)
    espaciado = np.array(imagen.GetSpacing(), dtype=float)
    lps = np.eye(4)
    lps[:3, :3] = direccion * espaciado  # cada columna: dirección del índice por su espaciado
    lps[:3, 3] = imagen.GetOrigin()
    afin = np.diag([-1.0, -1.0, 1.0, 1.0]) @ lps
    return datos, afin


def dicom_a_nifti_limpio(imagen: sitk.Image) -> bytes:
    """Convierte la imagen a un .nii.gz en memoria con solo geometría y vóxeles.

    No copia ningún tag DICOM: `descrip`, `aux_file`, `db_name` e `intent_name`
    quedan vacíos y el gzip no lleva nombre de archivo ni fecha.
    """
    datos, afin = imagen_a_volumen(imagen)
    if datos.dtype == np.float64:
        datos = datos.astype(np.float32)
    nifti = nib.Nifti1Image(datos, afin)
    for campo in ("descrip", "aux_file", "db_name", "intent_name"):
        nifti.header[campo] = b""
    nifti.header.set_qform(afin, code=1)
    nifti.header.set_sform(afin, code=1)
    return gzip.compress(nifti.to_bytes(), mtime=0)
