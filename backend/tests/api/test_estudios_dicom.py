"""CU02 con DICOM en .zip (tarea 1822): conversión a NIfTI sin metadatos, rechazos y procesamiento.

Todas las series son sintéticas: se generan aquí con SimpleITK, con un nombre y un
identificador de paciente inventados en los tags para comprobar que no llegan a lo guardado.
"""
import gzip
import io
import locale
import tempfile
import zipfile
from pathlib import Path

import nibabel as nib
import numpy as np
import pytest
import SimpleITK as sitk

from prosta_ai.api.admision import MSG_FORMATO_REFERENCIA
from prosta_ai.models import Estudio

from apoyo_api import nifti

NOMBRE_FALSO = "INVENTADO^PACIENTE^PRUEBA"
ID_FALSO = "ID-INVENTADO-4242"
ESPACIADO = (0.8, 0.8, 3.0)
ORIGEN = (-25.0, -20.0, 5.0)


def _volumen(nx=40, ny=36, nz=10, ruido=True) -> np.ndarray:
    """(z, y, x) int16 con un valor distinto por corte."""
    vol = np.zeros((nz, ny, nx), dtype=np.int16)
    if ruido:
        vol += np.random.default_rng(3).integers(0, 50, size=vol.shape, dtype=np.int16)
    for k in range(nz):
        vol[k] += 100 * (k + 1)
    return vol


def _cortes(vol: np.ndarray, uid_serie: str) -> list[bytes]:
    """Cada corte como DICOM Part 10 con tags de paciente inventados.

    Al escribir tags numéricos, GDCM deja el locale del proceso en «C» y las pruebas
    que vienen después leerían sus archivos en ASCII: se guarda y se restaura.
    """
    previo = locale.setlocale(locale.LC_ALL)
    try:
        return _escribir_cortes(vol, uid_serie)
    finally:
        locale.setlocale(locale.LC_ALL, previo)


def _escribir_cortes(vol: np.ndarray, uid_serie: str) -> list[bytes]:
    imagen = sitk.GetImageFromArray(vol)
    imagen.SetSpacing(ESPACIADO)
    imagen.SetOrigin(ORIGEN)
    escritor = sitk.ImageFileWriter()
    escritor.KeepOriginalImageUIDOn()
    salida = []
    with tempfile.TemporaryDirectory() as tmp:
        for k in range(imagen.GetDepth()):
            corte = imagen[:, :, k]
            tags = {
                "0010|0010": NOMBRE_FALSO,
                "0010|0020": ID_FALSO,
                "0008|0060": "MR",
                "0008|103e": "T2 axial sintetica",
                "0020|000d": "1.2.826.0.1.3680043.2.1125.7",
                "0020|000e": uid_serie,
                "0008|0018": f"{uid_serie}.{k + 1}",
                "0020|0037": "1.0\\0.0\\0.0\\0.0\\1.0\\0.0",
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


def _zip(miembros: list[tuple[str, bytes]], metodo=zipfile.ZIP_DEFLATED) -> bytes:
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", metodo) as zf:
        for nombre, datos in miembros:
            zf.writestr(nombre, datos)
    return buf.getvalue()


def _zip_serie(cortes: list[bytes], metodo=zipfile.ZIP_DEFLATED) -> bytes:
    return _zip([(f"serie/corte_{k:02d}.dcm", c) for k, c in enumerate(cortes)], metodo)


@pytest.fixture(scope="module")
def serie():
    vol = _volumen()
    return vol, _cortes(vol, "1.2.826.0.1.3680043.2.1125.70")


@pytest.fixture
def tmp_propio(tmp_path, monkeypatch):
    """Carpeta temporal del sistema dentro de la prueba, para ver qué queda en ella."""
    carpeta = tmp_path / "tmp_sistema"
    carpeta.mkdir()
    monkeypatch.setattr(tempfile, "tempdir", str(carpeta))
    return carpeta


def _cargar_zip(entorno, cab, contenido, referencia=None, nombre="serie.zip"):
    archivos = [("archivos", (nombre, contenido))]
    if referencia is not None:
        archivos.append(("referencia", referencia))
    return entorno.client.post("/api/estudios", files=archivos, headers=cab)


def _guardados(entorno) -> list[Path]:
    return sorted(p for p in entorno.almacen.raiz.rglob("*") if p.is_file())


# --- Carga válida ---------------------------------------------------------------------------

def test_carga_dicom_201_con_formato_dicom(entorno, serie):
    r = _cargar_zip(entorno, entorno.cabeceras(), _zip_serie(serie[1]))
    assert r.status_code == 201, r.text
    cuerpo = r.json()
    assert cuerpo["formato"] == "DICOM"
    assert cuerpo["estado"] == "listo para procesar"
    with entorno.app.state.fabrica_sesiones() as s:
        assert s.get(Estudio, cuerpo["id"]).formato == "DICOM"


def test_lo_guardado_es_nifti_sin_los_datos_del_paciente(entorno, serie):
    vol, cortes = serie
    codigo = _cargar_zip(entorno, entorno.cabeceras(), _zip_serie(cortes)).json()["codigo"]
    (archivo,) = entorno.archivos()
    assert archivo.ruta == f"estudios/{codigo}/imagen.nii.gz"

    en_disco = entorno.almacen.absoluta(archivo.ruta).read_bytes()
    crudo = gzip.decompress(en_disco)
    imagen = nib.Nifti1Image.from_bytes(crudo)
    # Los vóxeles son los de la serie (x, y, z) y el espaciado se conserva
    assert np.array_equal(np.asanyarray(imagen.dataobj), vol.transpose(2, 1, 0))
    assert np.allclose(imagen.header.get_zooms()[:3], ESPACIADO)
    # Ni la cabecera ni los bytes llevan el nombre o el identificador inventados
    for campo in ("descrip", "aux_file", "intent_name", "db_name"):
        assert imagen.header[campo].tobytes().strip(b"\x00") == b"", campo
    assert len(imagen.header.extensions) == 0
    for texto in (NOMBRE_FALSO, ID_FALSO, "INVENTADO", "T2 axial sintetica"):
        assert texto.encode() not in crudo
        assert texto.encode() not in en_disco
        assert texto.encode() not in archivo.ruta.encode()


def test_no_queda_ningun_dicom_en_disco(entorno, serie, tmp_propio):
    r = _cargar_zip(entorno, entorno.cabeceras(), _zip_serie(serie[1]))
    assert r.status_code == 201, r.text
    guardados = _guardados(entorno)
    assert [p.name for p in guardados] == ["imagen.nii.gz"]
    assert not any(p.suffix.lower() in (".dcm", ".zip") for p in guardados)
    # Ni los cortes extraídos ni el .zip quedan en la carpeta temporal
    assert list(tmp_propio.iterdir()) == []


def test_carga_dicom_con_referencia_nifti(entorno, serie):
    r = _cargar_zip(entorno, entorno.cabeceras(), _zip_serie(serie[1]),
                    referencia=("ref.nii.gz", nifti(forma=(40, 36, 10))))
    assert r.status_code == 201, r.text
    assert [a.ruta.rsplit("/", 1)[1] for a in entorno.archivos()] == ["imagen.nii.gz", "referencia.nii.gz"]


def test_detalle_con_formato_dicom(entorno, serie):
    cab = entorno.cabeceras()
    id_estudio = _cargar_zip(entorno, cab, _zip_serie(serie[1])).json()["id"]
    r = entorno.client.get(f"/api/estudios/{id_estudio}", headers=cab)
    assert r.status_code == 200
    assert r.json()["formato"] == "DICOM"


def test_procesar_estudio_dicom_con_el_pipeline_falso(entorno, serie):
    cab = entorno.cabeceras()
    id_estudio = _cargar_zip(entorno, cab, _zip_serie(serie[1])).json()["id"]
    r = entorno.client.post(f"/api/estudios/{id_estudio}/procesar", headers=cab)
    assert r.status_code == 201, r.text
    id_trabajo = r.json()["id"]
    assert entorno.servicio.procesar_siguiente() is True
    trabajo = entorno.client.get(f"/api/trabajos/{id_trabajo}", headers=cab).json()
    assert trabajo["estado"] == "completado", trabajo
    assert all(e["estado"] == "completado" for e in trabajo["etapas"])


# --- Rechazos: 422 y nada registrado --------------------------------------------------------

def test_rechaza_zip_slip(entorno, serie):
    contenido = _zip([("../../fuera.dcm", serie[1][0])] + [(f"c{k}.dcm", c) for k, c in enumerate(serie[1])])
    r = _cargar_zip(entorno, entorno.cabeceras(), contenido)
    assert r.status_code == 422
    assert r.json() == {"detalle": "El archivo .zip contiene rutas no permitidas."}
    assert entorno.nada_registrado()


def test_rechaza_varias_series(entorno, serie):
    otra = _cortes(_volumen(), "1.2.826.0.1.3680043.2.1125.71")
    miembros = [(f"a/c{k}.dcm", c) for k, c in enumerate(serie[1])] + [(f"b/c{k}.dcm", c) for k, c in enumerate(otra)]
    r = _cargar_zip(entorno, entorno.cabeceras(), _zip(miembros))
    assert r.status_code == 422
    assert r.json() == {
        "detalle": "El archivo .zip contiene 2 series DICOM; debe contener una sola serie axial T2."
    }
    assert entorno.nada_registrado()


def test_rechaza_zip_sin_dicom(entorno):
    contenido = _zip([("leeme.txt", b"sin imagenes"), ("volumen.nii.gz", nifti())])
    r = _cargar_zip(entorno, entorno.cabeceras(), contenido)
    assert r.status_code == 422
    assert r.json() == {"detalle": "El archivo .zip no contiene archivos DICOM."}
    assert entorno.nada_registrado()


def test_rechaza_zip_danado(entorno):
    r = _cargar_zip(entorno, entorno.cabeceras(), b"PK\x03\x04 esto no es un zip")
    assert r.status_code == 422
    assert r.json() == {"detalle": "El archivo no es un .zip válido o está dañado."}
    assert entorno.nada_registrado()


def test_la_referencia_sigue_siendo_nifti(entorno, serie):
    r = _cargar_zip(entorno, entorno.cabeceras(), _zip_serie(serie[1]),
                    referencia=("ref.zip", _zip_serie(serie[1])))
    assert r.status_code == 422
    assert r.json() == {"detalle": MSG_FORMATO_REFERENCIA}
    assert entorno.nada_registrado()


# --- Límites: cuenta el .zip tal como se sube -----------------------------------------------

def test_zip_mayor_que_el_limite_por_archivo(entorno_limitado):
    # 128 x 128 x 40 cortes int16 sin comprimir: unos 1,3 MB de .zip
    cortes = _cortes(_volumen(128, 128, 40, ruido=False), "1.2.826.0.1.3680043.2.1125.72")
    r = _cargar_zip(entorno_limitado, entorno_limitado.cabeceras(), _zip_serie(cortes, zipfile.ZIP_STORED))
    assert r.status_code == 422
    assert r.json() == {"detalle": "El archivo supera el máximo de 1 MB."}
    assert entorno_limitado.nada_registrado()


def test_limite_del_estudio_cuenta_el_zip_y_no_el_nifti_convertido(entorno_limitado):
    # El .zip (~0,66 MB, sin comprimir) más la referencia (~0,5 MB) pasan de 1 MB, aunque el
    # NIfTI convertido de un volumen tan regular ocupe pocos KB
    cortes = _cortes(_volumen(128, 128, 20, ruido=False), "1.2.826.0.1.3680043.2.1125.73")
    contenido = _zip_serie(cortes, zipfile.ZIP_STORED)
    referencia = nifti(forma=(64, 64, 32), comprimido=False)
    assert len(contenido) < 1024 * 1024 < len(contenido) + len(referencia)
    r = _cargar_zip(entorno_limitado, entorno_limitado.cabeceras(), contenido,
                    referencia=("ref.nii", referencia))
    assert r.status_code == 422, r.text
    assert r.json() == {"detalle": "El estudio supera el máximo de 1 MB."}
    assert entorno_limitado.nada_registrado()
