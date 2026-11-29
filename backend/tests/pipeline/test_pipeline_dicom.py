"""Lectura de DICOM en .zip y conversión a NIfTI sin metadatos (tarea 1822).

Todas las series son sintéticas: se generan aquí con SimpleITK, con un nombre y
un identificador inventados en los tags para comprobar que no llegan al NIfTI.
"""
import contextlib
import gzip
import io
import locale
import random
import tempfile
import zipfile
from pathlib import Path

import nibabel as nib
import numpy as np
import pytest
import SimpleITK as sitk

from prosta_ai.pipeline import dicom
from prosta_ai.pipeline.dicom import DicomInvalido, dicom_a_nifti_limpio, leer_zip_dicom
from prosta_ai.pipeline.errors import StageError
from prosta_ai.pipeline.io import load_volume

NOMBRE_FALSO = "PRUEBA^INVENTADA"
ID_FALSO = "ID-FALSO-0001"
ESPACIADO = (0.7, 0.7, 3.0)
ORIGEN = (-20.0, -15.0, 10.0)
NX, NY, NZ = 40, 36, 10


@contextlib.contextmanager
def _conservar_locale():
    """GDCM deja el locale del proceso en «C» al escribir los tags; después open() leería en ASCII."""
    previo = locale.setlocale(locale.LC_ALL)
    try:
        yield
    finally:
        locale.setlocale(locale.LC_ALL, previo)


@pytest.fixture(scope="module", autouse=True)
def _locale_del_modulo():
    # Red de seguridad: ninguna prueba posterior hereda el locale que deje este archivo
    with _conservar_locale():
        yield


def _volumen_sintetico() -> np.ndarray:
    """(z, y, x) con un valor distinto por corte, para saber si el orden se respeta."""
    rng = np.random.default_rng(7)
    vol = rng.integers(0, 50, size=(NZ, NY, NX)).astype(np.int16)
    for k in range(NZ):
        vol[k] += 100 * (k + 1)
    return vol


def _cortes_dicom(vol: np.ndarray, uid_serie: str, direccion=(1, 0, 0, 0, 1, 0, 0, 0, 1)) -> list[bytes]:
    """Escribe cada corte como un DICOM Part 10 y devuelve sus bytes, en orden de posición."""
    imagen = sitk.GetImageFromArray(vol)
    imagen.SetSpacing(ESPACIADO)
    imagen.SetOrigin(ORIGEN)
    imagen.SetDirection(direccion)
    escritor = sitk.ImageFileWriter()
    escritor.KeepOriginalImageUIDOn()
    filas = "\\".join(str(float(v)) for v in (direccion[0], direccion[3], direccion[6], direccion[1], direccion[4], direccion[7]))
    salida = []
    with _conservar_locale(), tempfile.TemporaryDirectory() as tmp:
        for k in range(imagen.GetDepth()):
            corte = imagen[:, :, k]
            tags = {
                "0010|0010": NOMBRE_FALSO,
                "0010|0020": ID_FALSO,
                "0008|0060": "MR",
                "0008|103e": "T2 axial sintetica",
                "0020|000d": "1.2.826.0.1.3680043.2.1125.1",
                "0020|000e": uid_serie,
                "0008|0018": f"{uid_serie}.{k + 1}",
                "0020|0037": filas,
                "0020|0032": "\\".join(str(v) for v in imagen.TransformIndexToPhysicalPoint((0, 0, k))),
                "0020|0013": str(k + 1),
                "0018|0050": str(ESPACIADO[2]),
            }
            for clave, valor in tags.items():
                corte.SetMetaData(clave, valor)
            ruta = Path(tmp) / f"c{k}.dcm"
            escritor.SetFileName(str(ruta))
            escritor.Execute(corte)
            salida.append(ruta.read_bytes())
    return salida


def _zip(miembros: list[tuple[str, bytes]]) -> bytes:
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as zf:
        for nombre, datos in miembros:
            zf.writestr(nombre, datos)
    return buf.getvalue()


@pytest.fixture(scope="module")
def serie():
    vol = _volumen_sintetico()
    return vol, _cortes_dicom(vol, "1.2.826.0.1.3680043.2.1125.10")


def test_escribir_la_serie_no_cambia_el_locale():
    previo = locale.setlocale(locale.LC_ALL)
    _cortes_dicom(_volumen_sintetico()[:3], "1.2.826.0.1.3680043.2.1125.40")
    assert locale.setlocale(locale.LC_ALL) == previo


def test_lee_la_serie_y_su_geometria(serie):
    vol, cortes = serie
    imagen = leer_zip_dicom(_zip([(f"estudio/corte_{k:02d}.dcm", c) for k, c in enumerate(cortes)]))
    assert imagen.GetSize() == (NX, NY, NZ)
    assert imagen.GetSpacing() == pytest.approx(ESPACIADO)
    assert imagen.GetOrigin() == pytest.approx(ORIGEN)
    assert np.array_equal(sitk.GetArrayFromImage(imagen), vol)


def test_ordena_los_cortes_por_posicion(serie):
    """El orden de los archivos en el .zip no tiene por qué ser el de los cortes."""
    vol, cortes = serie
    orden = list(range(NZ))
    random.Random(3).shuffle(orden)
    miembros = [(f"IM{i:04d}", cortes[k]) for i, k in enumerate(orden)]
    imagen = leer_zip_dicom(_zip(miembros))
    assert np.array_equal(sitk.GetArrayFromImage(imagen), vol)
    assert imagen.GetSpacing()[2] == pytest.approx(ESPACIADO[2])
    assert imagen.GetOrigin() == pytest.approx(ORIGEN)


def test_acepta_ruta_e_ignora_archivos_que_no_son_dicom(tmp_path, serie):
    vol, cortes = serie
    p = tmp_path / "serie.zip"
    p.write_bytes(_zip([("LEEME.txt", b"notas"), ("__MACOSX/._x", b"x")] + [(f"{k}.dcm", c) for k, c in enumerate(cortes)]))
    imagen = leer_zip_dicom(p)
    assert np.array_equal(sitk.GetArrayFromImage(imagen), vol)


def test_nifti_limpio_sin_metadatos_y_con_geometria(serie):
    vol, cortes = serie
    imagen = leer_zip_dicom(_zip([(f"{k}.dcm", c) for k, c in enumerate(cortes)]))
    datos = dicom_a_nifti_limpio(imagen)
    crudo = gzip.decompress(datos)
    for texto in (NOMBRE_FALSO, ID_FALSO, "PRUEBA", "INVENTADA", "sintetica"):
        assert texto.encode() not in crudo and texto.encode() not in datos
    nifti = nib.Nifti1Image.from_bytes(crudo)
    assert bytes(nifti.header["descrip"]).strip(b"\0") == b""
    assert nifti.shape == (NX, NY, NZ)
    assert nifti.header.get_zooms() == pytest.approx(ESPACIADO)
    esperado = np.diag([-ESPACIADO[0], -ESPACIADO[1], ESPACIADO[2], 1.0])
    esperado[:3, 3] = (-ORIGEN[0], -ORIGEN[1], ORIGEN[2])  # LPS -> RAS
    assert np.allclose(nifti.affine, esperado)
    assert np.array_equal(np.asarray(nifti.dataobj), vol.transpose(2, 1, 0))


def test_load_volume_lee_el_zip(tmp_path, serie):
    vol, cortes = serie
    p = tmp_path / "estudio.zip"
    p.write_bytes(_zip([(f"{k}.dcm", c) for k, c in enumerate(cortes)]))
    v = load_volume([p], "DICOM")
    assert v.data.shape == (NX, NY, NZ) and v.data.dtype == np.float32
    assert v.spacing == pytest.approx(ESPACIADO)


@pytest.mark.parametrize("nombre", ["../fuera.dcm", "estudio/../../fuera.dcm", "/etc/fuera.dcm", "..\\fuera.dcm", "C:/fuera.dcm"])
def test_zip_slip_rechazado(serie, nombre):
    _, cortes = serie
    with pytest.raises(DicomInvalido, match="rutas no permitidas"):
        leer_zip_dicom(_zip([(f"{k}.dcm", c) for k, c in enumerate(cortes)] + [(nombre, cortes[0])]))


def test_varias_series_rechazadas(serie):
    vol, cortes = serie
    otra = _cortes_dicom(vol, "1.2.826.0.1.3680043.2.1125.20")
    miembros = [(f"a{k}.dcm", c) for k, c in enumerate(cortes)] + [(f"b{k}.dcm", c) for k, c in enumerate(otra)]
    with pytest.raises(DicomInvalido, match="2 series"):
        leer_zip_dicom(_zip(miembros))


def test_zip_sin_dicom_rechazado():
    with pytest.raises(DicomInvalido, match="no contiene archivos DICOM"):
        leer_zip_dicom(_zip([("nota.txt", b"hola"), ("imagen.png", b"\x89PNG")]))


def test_zip_danado_rechazado():
    with pytest.raises(DicomInvalido, match="no es un .zip válido"):
        leer_zip_dicom(b"esto no es un zip")


def test_pocos_cortes_rechazados(serie):
    _, cortes = serie
    with pytest.raises(DicomInvalido, match="cortes"):
        leer_zip_dicom(_zip([(f"{k}.dcm", c) for k, c in enumerate(cortes[:4])]))


def test_serie_no_axial_rechazada():
    vol = _volumen_sintetico()
    sagital = (0, 0, 1, 1, 0, 0, 0, 1, 0)  # normal de los cortes por el eje izquierda-derecha
    cortes = _cortes_dicom(vol, "1.2.826.0.1.3680043.2.1125.30", direccion=sagital)
    with pytest.raises(DicomInvalido, match="no es axial"):
        leer_zip_dicom(_zip([(f"{k}.dcm", c) for k, c in enumerate(cortes)]))


def test_tamano_descomprimido_maximo(monkeypatch, serie):
    _, cortes = serie
    monkeypatch.setattr(dicom, "MAX_BYTES_DESCOMPRIMIDOS", 1000)
    with pytest.raises(DicomInvalido, match="demasiado grande"):
        leer_zip_dicom(_zip([(f"{k}.dcm", c) for k, c in enumerate(cortes)]))


def test_dicom_invalido_es_error_de_control_de_calidad():
    with pytest.raises(StageError) as e:
        leer_zip_dicom(_zip([("nota.txt", b"hola")]))
    assert e.value.stage == "control de calidad"
