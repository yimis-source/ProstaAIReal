"""Malla de superficie de la ROI (GET /api/trabajos/{id}/malla) con máscaras sintéticas.

El extractor se prueba con cubos de tamaño conocido; la ruta, con la esfera del
pipeline falso (vóxeles de 1,5 x 1,5 x 3 mm). Nunca se usan datos reales.
"""
import gzip
from io import BytesIO

import nibabel as nib
import numpy as np
from PIL import Image

from apoyo_procesamiento import referencia_nifti, volumen_nifti
from prosta_ai.pipeline.malla import malla_de_mascara

ESPACIADO = (1.5, 1.5, 3.0)
SIN_RESULTADO = {"detalle": "El trabajo no tiene resultado disponible."}
NO_ENCONTRADO = {"detalle": "Trabajo no encontrado."}


def _cubo(n, forma=(10, 10, 10), inicio=(2, 2, 2)) -> np.ndarray:
    m = np.zeros(forma, dtype=bool)
    m[tuple(slice(i, i + n) for i in inicio)] = True
    return m


def _afin(espaciado=ESPACIADO, origen=(0.0, 0.0, 0.0)) -> np.ndarray:
    a = np.diag([*espaciado, 1.0])
    a[:3, 3] = origen
    return a


def _extension(vertices) -> np.ndarray:
    v = np.asarray(vertices, dtype=float)
    return v.max(axis=0) - v.min(axis=0)


def _normales(malla) -> np.ndarray:
    v, f = malla.vertices, malla.caras
    return np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]])


# --- extractor ---

def test_cubo_da_doce_triangulos_por_cara_de_voxel_y_vertices_de_la_superficie():
    for n in (1, 3):
        malla = malla_de_mascara(_cubo(n), _afin((1.0, 1.0, 1.0)))
        assert len(malla.caras) == 12 * n * n  # 6 lados, n² cuadrados, 2 triángulos
        assert len(malla.vertices) == (n + 1) ** 3 - max(n - 1, 0) ** 3
        assert malla.caras.min() == 0 and malla.caras.max() == len(malla.vertices) - 1


def test_vertices_en_mm_segun_el_espaciado():
    malla = malla_de_mascara(_cubo(4), _afin(ESPACIADO))
    np.testing.assert_allclose(_extension(malla.vertices), [6.0, 6.0, 12.0])
    assert malla.espaciado == ESPACIADO


def test_ejes_siguen_la_forma_del_volumen():
    # Caja de 2 x 3 x 5 vóxeles: la extensión respeta el orden (x, y, z)
    m = np.zeros((8, 8, 8), dtype=bool)
    m[1:3, 1:4, 1:6] = True
    malla = malla_de_mascara(m, _afin((1.0, 2.0, 0.5)))
    np.testing.assert_allclose(_extension(malla.vertices), [2.0, 6.0, 2.5])


def test_origen_y_esquinas_de_voxel_en_coordenadas_fisicas():
    # Vóxel único en (2, 2, 2): sus esquinas en el índice 1,5 y 2,5 de cada eje
    malla = malla_de_mascara(_cubo(1), _afin(ESPACIADO, origen=(-10.0, 5.0, 20.0)))
    v = malla.vertices
    np.testing.assert_allclose(v.min(axis=0), [-10 + 1.5 * 1.5, 5 + 1.5 * 1.5, 20 + 3 * 1.5])
    np.testing.assert_allclose(v.max(axis=0), [-10 + 1.5 * 2.5, 5 + 1.5 * 2.5, 20 + 3 * 2.5])


def test_normales_hacia_fuera():
    malla = malla_de_mascara(_cubo(3), _afin(ESPACIADO))
    centro = malla.vertices.mean(axis=0)
    v, f = malla.vertices, malla.caras
    baricentros = (v[f[:, 0]] + v[f[:, 1]] + v[f[:, 2]]) / 3
    assert (np.einsum("ij,ij->i", _normales(malla), baricentros - centro) > 0).all()


def test_mascara_grande_se_reduce_bajo_el_limite():
    m = _cubo(80, forma=(90, 90, 90), inicio=(5, 5, 5))  # 76 800 triángulos sin reducir
    malla = malla_de_mascara(m, _afin((1.0, 1.0, 1.0)), max_triangulos=60_000)
    assert 0 < len(malla.caras) <= 60_000
    assert malla.espaciado[0] > 1.0
    # La forma se conserva aproximadamente (el bloque puede redondear hacia fuera)
    assert (np.abs(_extension(malla.vertices) - 80) <= 2 * malla.espaciado[0]).all()


def test_volumen_lleva_la_forma_y_la_afin_originales_aunque_se_submuestree():
    m = _cubo(80, forma=(90, 90, 90), inicio=(5, 5, 5))
    afin = _afin((1.0, 1.0, 2.0), origen=(-3.0, 4.0, 7.5))
    cuerpo = malla_de_mascara(m, afin, max_triangulos=60_000).como_json()
    assert cuerpo["volumen"]["forma"] == [90, 90, 90]
    np.testing.assert_allclose(cuerpo["volumen"]["afin"], afin)


def test_mascara_vacia_da_malla_vacia():
    malla = malla_de_mascara(np.zeros((4, 4, 4), dtype=bool), _afin())
    assert len(malla.vertices) == 0 and len(malla.caras) == 0
    assert malla.como_json()["unidades"] == "mm"


# --- GET /api/trabajos/{id}/malla ---

def _trabajo(entorno, cab, procesar=True) -> int:
    r = entorno.cargar(cab, volumen_nifti(), referencia=referencia_nifti())
    assert r.status_code == 201, r.text
    r = entorno.client.post(f"/api/estudios/{r.json()['id']}/procesar", headers=cab)
    assert r.status_code == 201, r.text
    if procesar:
        assert entorno.servicio.procesar_siguiente() is True
    return r.json()["id"]


def _malla(entorno, cab, id_trabajo):
    return entorno.client.get(f"/api/trabajos/{id_trabajo}/malla", headers=cab)


def test_malla_de_la_esfera_en_mm(entorno):
    cab = entorno.cabeceras()
    r = _malla(entorno, cab, _trabajo(entorno, cab))
    assert r.status_code == 200, r.text
    cuerpo = r.json()
    assert set(cuerpo) == {"vertices", "caras", "espaciado", "unidades", "volumen"}
    assert cuerpo["unidades"] == "mm" and cuerpo["espaciado"] == list(ESPACIADO)
    caras = np.asarray(cuerpo["caras"])
    assert caras.shape[1] == 3 and 0 < len(caras) <= 60_000
    assert caras.max() == len(cuerpo["vertices"]) - 1
    # La máscara del pipeline falso es la referencia: extensión = vóxeles ocupados x espaciado
    ref = nib.Nifti1Image.from_bytes(gzip.decompress(referencia_nifti())).get_fdata() > 0
    ocupados = np.argwhere(ref)
    esperada = (ocupados.max(axis=0) - ocupados.min(axis=0) + 1) * np.array(ESPACIADO)
    np.testing.assert_allclose(_extension(cuerpo["vertices"]), esperada)


def test_volumen_de_la_malla_alinea_los_cortes_png(entorno):
    """La forma es la del resultado y la afín lleva los píxeles de la ROI del PNG a la malla.

    El PNG del corte k es el corte axial girado (fila 0 arriba): la columna c es el índice x
    y la fila f el índice y = forma_y - 1 - f. Así lo ubica el visor 3D.
    """
    cab = entorno.cabeceras()
    id_trabajo = _trabajo(entorno, cab)
    volumen = _malla(entorno, cab, id_trabajo).json()["volumen"]
    resultado = entorno.client.get(f"/api/trabajos/{id_trabajo}/resultado", headers=cab).json()
    assert volumen["forma"] == resultado["forma"]
    afin = np.asarray(volumen["afin"])
    assert afin.shape == (4, 4)
    np.testing.assert_allclose(np.sqrt((afin[:3, :3] ** 2).sum(axis=0)), ESPACIADO)

    vertices = np.asarray(_malla(entorno, cab, id_trabajo).json()["vertices"])
    minimo, maximo = vertices.min(axis=0), vertices.max(axis=0)
    nx, ny, nz = volumen["forma"]
    k = nz // 2
    r = entorno.client.get(f"/api/trabajos/{id_trabajo}/corte/{k}?capa=mascara", headers=cab)
    png = np.asarray(Image.open(BytesIO(r.content)))
    assert png.shape[:2] == (ny, nx)  # alto = y, ancho = x
    filas, columnas = np.nonzero(png[..., 3])
    assert len(filas) > 0
    indices = np.stack([columnas, ny - 1 - filas, np.full_like(filas, k), np.ones_like(filas)])
    mm = (afin @ indices)[:3].T
    assert ((mm >= minimo) & (mm <= maximo)).all()
    # Y píxel a píxel: los de la ROI del PNG son justo los vóxeles marcados del corte k
    ref = nib.as_closest_canonical(nib.Nifti1Image.from_bytes(gzip.decompress(referencia_nifti())))
    corte_ref = np.asarray(ref.dataobj)[:, :, k] > 0
    marcados = np.zeros((nx, ny), dtype=bool)
    marcados[columnas, ny - 1 - filas] = True
    np.testing.assert_array_equal(marcados, corte_ref)


def test_malla_se_cachea_por_trabajo(entorno):
    cab = entorno.cabeceras()
    id_trabajo = _trabajo(entorno, cab)
    primera = _malla(entorno, cab, id_trabajo)
    assert len(entorno.app.state.cache_mallas) == 1
    segunda = _malla(entorno, cab, id_trabajo)
    assert segunda.content == primera.content and len(entorno.app.state.cache_mallas) == 1


def test_malla_de_trabajo_no_completado_da_404(entorno):
    cab = entorno.cabeceras()
    r = _malla(entorno, cab, _trabajo(entorno, cab, procesar=False))
    assert r.status_code == 404 and r.json() == SIN_RESULTADO


def test_malla_ajena_o_inexistente_da_404(entorno):
    id_trabajo = _trabajo(entorno, entorno.cabeceras("ana"))
    otro = entorno.cabeceras("beto")
    for id_ in (id_trabajo, 999):
        r = _malla(entorno, otro, id_)
        assert r.status_code == 404 and r.json() == NO_ENCONTRADO


def test_malla_sin_token_da_401(entorno):
    id_trabajo = _trabajo(entorno, entorno.cabeceras())
    assert entorno.client.get(f"/api/trabajos/{id_trabajo}/malla").status_code == 401
