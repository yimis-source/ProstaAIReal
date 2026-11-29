"""Paridad con la versión base (1826): eliminar un estudio y exportar su resultado en .zip.

Con el pipeline falso (no carga el modelo): esfera de 16x16x8 y su máscara.
"""
import gzip
import json
import zipfile
from io import BytesIO

import nibabel as nib
import numpy as np
from PIL import Image

from apoyo_procesamiento import INFO_FALSA, referencia_nifti, volumen_nifti
from prosta_ai.constantes import AVISO_EXPERIMENTAL, EN_PROCESO
from prosta_ai.models import Archivo, Estudio, EtapaTrabajo, Resultado, Trabajo
from prosta_ai.repositories import RepositorioTrabajos

# Nombre y alias reconocibles: no deben aparecer en nada de lo exportado
ALIAS = "ana-ruiz"
NOMBRE_ORIGINAL = "perez_gomez_rm.nii.gz"
NO_ENCONTRADO = {"detalle": "Estudio no encontrado."}
PROCESANDO = {"detalle": "El estudio se está procesando; espere a que termine."}
TRABAJO_NO_ENCONTRADO = {"detalle": "Trabajo no encontrado."}
SIN_RESULTADO = {"detalle": "El trabajo no tiene resultado disponible."}


def _estudio(entorno, cab, referencia=True) -> int:
    r = entorno.client.post(
        "/api/estudios", headers=cab,
        files=[("archivos", (NOMBRE_ORIGINAL, volumen_nifti()))]
        + ([("referencia", ("ref_perez.nii.gz", referencia_nifti()))] if referencia else []),
    )
    assert r.status_code == 201, r.text
    return r.json()["id"]


def _trabajo(entorno, cab, id_estudio, procesar=True) -> int:
    r = entorno.client.post(f"/api/estudios/{id_estudio}/procesar", headers=cab)
    assert r.status_code == 201, r.text
    if procesar:
        assert entorno.servicio.procesar_siguiente() is True
    return r.json()["id"]


def _eliminar(entorno, cab, id_estudio):
    return entorno.client.delete(f"/api/estudios/{id_estudio}", headers=cab)


def _exportar(entorno, cab, id_trabajo):
    return entorno.client.get(f"/api/trabajos/{id_trabajo}/exportar", headers=cab)


def _archivos_en_disco(entorno) -> list:
    return [p for p in entorno.almacen.raiz.rglob("*") if p.is_file()]


# --- DELETE /api/estudios/{id} ---

def test_eliminar_borra_base_y_disco(entorno):
    cab = entorno.cabeceras(ALIAS)
    id_estudio = _estudio(entorno, cab)
    _trabajo(entorno, cab, id_estudio)
    # Un segundo trabajo: las salidas de todos deben irse
    _trabajo(entorno, cab, id_estudio)
    # Ver el resultado llena los cachés de volúmenes y mallas
    assert entorno.client.get("/api/trabajos/1/resultado", headers=cab).status_code == 200
    assert len(_archivos_en_disco(entorno)) == 2 + 2 * 3

    r = _eliminar(entorno, cab, id_estudio)
    assert r.status_code == 204 and r.content == b""
    for modelo in (Estudio, Archivo, Trabajo, EtapaTrabajo, Resultado):
        assert entorno.contar(modelo) == 0, modelo.__name__
    assert _archivos_en_disco(entorno) == []
    assert not entorno.almacen.carpeta_estudio("EST-0001").exists()
    assert len(entorno.app.state.cache_volumenes) == 0
    # Ya no existe: detalle, historial y un segundo borrado
    assert entorno.client.get(f"/api/estudios/{id_estudio}", headers=cab).status_code == 404
    assert entorno.client.get("/api/estudios", headers=cab).json() == []
    assert _eliminar(entorno, cab, id_estudio).status_code == 404


def test_eliminar_estudio_sin_trabajos(entorno):
    cab = entorno.cabeceras()
    id_estudio = _estudio(entorno, cab, referencia=False)
    assert _eliminar(entorno, cab, id_estudio).status_code == 204
    assert entorno.nada_registrado()


def test_eliminar_no_toca_otros_estudios(entorno):
    cab = entorno.cabeceras()
    uno, otro = _estudio(entorno, cab), _estudio(entorno, cab)
    _trabajo(entorno, cab, uno)
    id_otro = _trabajo(entorno, cab, otro)
    assert _eliminar(entorno, cab, uno).status_code == 204
    assert entorno.contar(Estudio) == 1 and entorno.contar(Resultado) == 1
    assert not entorno.almacen.carpeta_estudio("EST-0001").exists()
    assert entorno.almacen.carpeta_trabajo("EST-0002", id_otro).is_dir()
    assert _exportar(entorno, cab, id_otro).status_code == 200


def test_eliminar_ajeno_o_inexistente_da_404(entorno):
    id_estudio = _estudio(entorno, entorno.cabeceras("ana"))
    _trabajo(entorno, entorno.cabeceras("ana"), id_estudio)
    intruso = entorno.cabeceras("beto")
    for id_pedido in (id_estudio, 999):
        r = _eliminar(entorno, intruso, id_pedido)
        assert r.status_code == 404 and r.json() == NO_ENCONTRADO
    # Nada se borró
    assert entorno.contar(Estudio) == 1 and entorno.contar(Resultado) == 1
    assert len(_archivos_en_disco(entorno)) == 2 + 3


def test_eliminar_sin_token_da_401(entorno):
    id_estudio = _estudio(entorno, entorno.cabeceras())
    assert entorno.client.delete(f"/api/estudios/{id_estudio}").status_code == 401
    assert entorno.contar(Estudio) == 1


def test_eliminar_con_trabajo_pendiente_o_en_proceso_da_409(entorno):
    cab = entorno.cabeceras()
    id_estudio = _estudio(entorno, cab)
    id_trabajo = _trabajo(entorno, cab, id_estudio, procesar=False)
    r = _eliminar(entorno, cab, id_estudio)
    assert r.status_code == 409 and r.json() == PROCESANDO
    with entorno.app.state.fabrica_sesiones() as s:
        repo = RepositorioTrabajos(s)
        repo.iniciar(repo.obtener(id_trabajo))
        s.commit()
        assert repo.obtener(id_trabajo).estado == EN_PROCESO
    r = _eliminar(entorno, cab, id_estudio)
    assert r.status_code == 409 and r.json() == PROCESANDO
    assert entorno.contar(Estudio) == 1 and entorno.contar(Trabajo) == 1
    assert len(_archivos_en_disco(entorno)) == 2


def test_eliminar_si_falla_la_base_no_queda_a_medias(entorno, monkeypatch):
    cab = entorno.cabeceras()
    id_estudio = _estudio(entorno, cab)
    _trabajo(entorno, cab, id_estudio)
    antes = sorted(p.relative_to(entorno.almacen.raiz) for p in _archivos_en_disco(entorno))

    from prosta_ai.repositories import RepositorioEstudios

    def _falla(self, estudio):
        raise RuntimeError("falla de prueba")

    monkeypatch.setattr(RepositorioEstudios, "eliminar", _falla)
    r = _eliminar(entorno, cab, id_estudio)
    assert r.status_code == 500
    assert r.json() == {"detalle": "No se pudo eliminar el estudio. Intente de nuevo."}
    # La base sigue igual y la carpeta volvió a su sitio
    assert entorno.contar(Estudio) == 1 and entorno.contar(Resultado) == 1
    despues = sorted(p.relative_to(entorno.almacen.raiz) for p in _archivos_en_disco(entorno))
    assert despues == antes


# --- GET /api/trabajos/{id}/exportar ---

def _zip(r) -> zipfile.ZipFile:
    assert r.status_code == 200, r.text
    assert r.headers["content-type"] == "application/zip"
    return zipfile.ZipFile(BytesIO(r.content))


def test_exportar_da_zip_con_mascara_imagen_y_resumen(entorno):
    cab = entorno.cabeceras(ALIAS)
    id_trabajo = _trabajo(entorno, cab, _estudio(entorno, cab))
    r = _exportar(entorno, cab, id_trabajo)
    z = _zip(r)
    assert r.headers["content-disposition"] == f'attachment; filename="EST-0001_trabajo-{id_trabajo}.zip"'
    assert sorted(z.namelist()) == ["imagen_roi.png", "mascara_roi.nii.gz", "resultado.json"]
    assert z.testzip() is None


def test_exportar_mascara_es_nifti_en_la_rejilla_original(entorno):
    cab = entorno.cabeceras()
    id_trabajo = _trabajo(entorno, cab, _estudio(entorno, cab))
    z = _zip(_exportar(entorno, cab, id_trabajo))
    mascara = nib.Nifti1Image.from_bytes(gzip.decompress(z.read("mascara_roi.nii.gz")))
    original = nib.Nifti1Image.from_bytes(gzip.decompress(volumen_nifti()))
    assert mascara.shape == original.shape == (16, 16, 8)
    np.testing.assert_allclose(mascara.affine, original.affine)
    datos = np.asarray(mascara.dataobj)
    assert set(np.unique(datos)) <= {0, 1} and datos.sum() > 0


def test_exportar_imagen_es_png_valido(entorno):
    cab = entorno.cabeceras()
    id_trabajo = _trabajo(entorno, cab, _estudio(entorno, cab))
    z = _zip(_exportar(entorno, cab, id_trabajo))
    crudo = z.read("imagen_roi.png")
    assert crudo.startswith(b"\x89PNG\r\n\x1a\n")
    imagen = Image.open(BytesIO(crudo))
    imagen.verify()
    assert imagen.format == "PNG"


def test_exportar_resumen_sin_datos_personales(entorno):
    cab = entorno.cabeceras(ALIAS)
    id_trabajo = _trabajo(entorno, cab, _estudio(entorno, cab))
    z = _zip(_exportar(entorno, cab, id_trabajo))
    resumen = json.loads(z.read("resultado.json"))
    assert resumen["codigo"] == "EST-0001" and resumen["id_trabajo"] == id_trabajo
    assert resumen["modelo"] == {"nombre": INFO_FALSA["nombre"], "version": INFO_FALSA["version"]}
    assert resumen["dice"] == 1.0 and resumen["iou"] == 1.0
    assert resumen["tiempo_total_s"] >= 0 and len(resumen["etapas"]) == 5
    assert resumen["aviso"] == AVISO_EXPERIMENTAL
    assert not {"alias", "usuario", "id_usuario", "nombre_original"} & set(resumen)
    # Ni el alias ni los nombres originales en ningún archivo del .zip
    for nombre in z.namelist():
        crudo = z.read(nombre)
        if nombre.endswith(".gz"):
            crudo = gzip.decompress(crudo)
        for prohibido in (ALIAS, "perez", "gomez"):
            assert prohibido.encode() not in crudo, (nombre, prohibido)
            assert prohibido not in nombre


def test_exportar_sin_referencia_da_dice_e_iou_null(entorno):
    cab = entorno.cabeceras()
    id_trabajo = _trabajo(entorno, cab, _estudio(entorno, cab, referencia=False))
    resumen = json.loads(_zip(_exportar(entorno, cab, id_trabajo)).read("resultado.json"))
    assert resumen["dice"] is None and resumen["iou"] is None


def test_exportar_ajeno_o_inexistente_da_404(entorno):
    cab = entorno.cabeceras("ana")
    id_trabajo = _trabajo(entorno, cab, _estudio(entorno, cab))
    intruso = entorno.cabeceras("beto")
    for id_pedido in (id_trabajo, 999):
        r = _exportar(entorno, intruso, id_pedido)
        assert r.status_code == 404 and r.json() == TRABAJO_NO_ENCONTRADO


def test_exportar_no_completado_da_404(entorno):
    cab = entorno.cabeceras()
    id_trabajo = _trabajo(entorno, cab, _estudio(entorno, cab), procesar=False)
    r = _exportar(entorno, cab, id_trabajo)
    assert r.status_code == 404 and r.json() == SIN_RESULTADO


def test_exportar_sin_token_da_401(entorno):
    cab = entorno.cabeceras()
    id_trabajo = _trabajo(entorno, cab, _estudio(entorno, cab))
    assert entorno.client.get(f"/api/trabajos/{id_trabajo}/exportar").status_code == 401
