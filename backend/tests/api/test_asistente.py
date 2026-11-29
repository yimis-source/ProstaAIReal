"""CU06 por la API: POST /api/asistente (contrato 4.11)."""
from apoyo_procesamiento import referencia_nifti, volumen_nifti
from prosta_ai.assistant import RESPUESTA_RECHAZO, Asistente
from prosta_ai.constantes import AVISO_EXPERIMENTAL

RUTA = "/api/asistente"


def _trabajo(entorno, cab, referencia=True) -> int:
    r = entorno.cargar(cab, volumen_nifti(), referencia=referencia_nifti() if referencia else None)
    assert r.status_code == 201, r.text
    r = entorno.client.post(f"/api/estudios/{r.json()['id']}/procesar", headers=cab)
    assert r.status_code == 201, r.text
    assert entorno.servicio.procesar_siguiente() is True
    return r.json()["id"]


def _preguntar(entorno, cab, **cuerpo):
    return entorno.client.post(RUTA, json=cuerpo, headers=cab)


def test_pide_token(entorno):
    assert entorno.client.post(RUTA, json={"pregunta": "hola"}).status_code == 401


def test_responde_con_el_cuerpo_del_contrato(entorno):
    cab = entorno.cabeceras()
    r = _preguntar(entorno, cab, pregunta="¿Cómo cargo un estudio?", pantalla="cargar")
    assert r.status_code == 200, r.text
    cuerpo = r.json()
    assert set(cuerpo) == {"respuesta", "tema", "sugerencias", "aviso", "fuente"}
    assert cuerpo["tema"] == "cargar" and cuerpo["fuente"] == "reglas"
    assert cuerpo["aviso"] == AVISO_EXPERIMENTAL


def test_pregunta_clinica_rechazada(entorno):
    r = _preguntar(entorno, entorno.cabeceras(), pregunta="¿Tengo cáncer de próstata?")
    assert r.status_code == 200
    assert r.json()["tema"] == "clinico" and r.json()["respuesta"] == RESPUESTA_RECHAZO


def test_pregunta_vacia_o_larga_da_422(entorno):
    cab = entorno.cabeceras()
    for pregunta in ("", "   ", "a" * 501):
        r = _preguntar(entorno, cab, pregunta=pregunta)
        assert r.status_code == 422, pregunta
        assert r.json() == {"detalle": "Datos no válidos.", "campos": ["pregunta"]}
    assert _preguntar(entorno, cab).status_code == 422
    assert _preguntar(entorno, cab, pregunta="a" * 500).status_code == 200


def test_contexto_del_trabajo_propio(entorno):
    cab = entorno.cabeceras()
    id_trabajo = _trabajo(entorno, cab)
    r = _preguntar(entorno, cab, pregunta="¿Qué Dice obtuvo mi trabajo?", pantalla="roi", id_trabajo=id_trabajo)
    assert r.status_code == 200, r.text
    assert r.json()["tema"] == "ctx_metricas" and "Dice 1.000" in r.json()["respuesta"]
    r = _preguntar(entorno, cab, pregunta="¿Cuántos cortes tiene mi estudio?", id_trabajo=id_trabajo)
    assert r.json()["tema"] == "ctx_cortes" and "8 cortes" in r.json()["respuesta"]


def test_trabajo_ajeno_da_404(entorno):
    id_trabajo = _trabajo(entorno, entorno.cabeceras("ana"))
    r = _preguntar(entorno, entorno.cabeceras("beto"), pregunta="¿Cómo va mi trabajo?", id_trabajo=id_trabajo)
    assert r.status_code == 404
    assert r.json() == {"detalle": "Trabajo no encontrado."}


def test_trabajo_inexistente_da_404(entorno):
    r = _preguntar(entorno, entorno.cabeceras(), pregunta="¿Cómo va mi trabajo?", id_trabajo=999)
    assert r.status_code == 404


def test_proveedor_llm_clinico_se_filtra_en_la_ruta(entorno):
    class LLMClinico:
        nombre = "falso"

        def generar(self, sistema, mensaje):
            return "Tu próstata se ve sana, no necesitas tratamiento."

    entorno.app.state.asistente = Asistente(LLMClinico())
    r = _preguntar(entorno, entorno.cabeceras(), pregunta="¿Qué muestra la ROI?", pantalla="roi")
    assert r.status_code == 200
    assert r.json()["respuesta"] == RESPUESTA_RECHAZO and r.json()["tema"] == "clinico"


def test_ollama_caido_responde_reglas(tmp_path):
    from apoyo_api import Entorno

    # Puerto sin servidor: la conexión falla y responde el motor por reglas
    e = Entorno(tmp_path, asistente_proveedor="ollama", ollama_url="http://127.0.0.1:9", ollama_timeout_s=1)
    try:
        r = _preguntar(e, e.cabeceras(), pregunta="¿Cómo cargo un estudio?")
        assert r.status_code == 200 and r.json()["fuente"] == "reglas" and r.json()["tema"] == "cargar"
    finally:
        e.cerrar()
