"""Motor por reglas del asistente (CU06): temas principales, pantalla y contexto del trabajo."""
import pytest

from prosta_ai.assistant import ContextoTrabajo, MotorReglas, responder
from prosta_ai.assistant.conocimiento import PANTALLAS, POR_ID, TEMAS
from prosta_ai.constantes import AVISO_EXPERIMENTAL

ETAPAS_OK = (("control de calidad", "completado"), ("preparación", "completado"),
             ("segmentación", "completado"), ("ROI", "completado"), ("evaluación", "completado"))


@pytest.mark.parametrize("pregunta, tema", [
    ("hola", "saludo"),
    ("¿Qué es Prosta-AI?", "que_es"),
    ("¿por dónde empiezo?", "flujo"),
    ("¿Cómo entro por primera vez?", "acceso"),
    ("como subo un archivo nifti", "cargar"),
    ("¿puedo cargar un DICOM en zip?", "cargar"),
    ("¿cuánto puede pesar el archivo?", "formatos"),
    ("me sale formato no admitido", "rechazo_carga"),
    ("¿para qué sirve la máscara de referencia?", "mascara_referencia"),
    ("¿Cómo proceso un estudio?", "procesar"),
    ("¿qué hace cada etapa?", "etapas"),
    ("¿cómo vuelvo a procesar?", "procesar_de_nuevo"),
    ("¿por qué falló el procesamiento?", "error_proceso"),
    ("¿cómo cambio de corte?", "ver_roi"),
    ("quiero ver la ROI en 3D", "vista_3d"),
    ("¿cómo oculto la máscara?", "mostrar_mascara"),
    ("¿qué es la ROI?", "roi_que_es"),
    ("¿qué significa un Dice de 0.6?", "metricas"),
    ("¿el IoU es menor que el Dice?", "metricas"),
    ("¿dónde están mis estudios?", "mis_estudios"),
    ("¿qué quiere decir sesión no válida?", "mensajes_api"),
    ("no hay conexión con la API", "mensajes_api"),
    ("¿quién puede ver mis estudios?", "privacidad"),
    ("¿puedo confiar en la ROI?", "limitaciones"),
    ("¿Qué puede hacer este asistente?", "asistente"),
    ("¿qué no hace el asistente?", "asistente"),
    ("¿el asistente toma decisiones por mí?", "asistente"),
    ("¿qué puedes hacer?", "saludo"),
])
def test_temas_principales(pregunta, tema):
    r = responder(pregunta)
    assert r["tema"] == tema
    assert r["respuesta"] == POR_ID[tema].respuesta
    assert r["aviso"] == AVISO_EXPERIMENTAL and r["fuente"] == "reglas"


def test_cada_sugerencia_lleva_a_su_tema():
    for tema in TEMAS:
        assert responder(tema.sugerencia)["tema"] == tema.id, tema.sugerencia


def test_respuesta_tiene_los_campos_del_contrato():
    r = responder("¿Cómo cargo un estudio?")
    assert set(r) == {"respuesta", "tema", "sugerencias", "aviso", "fuente"}
    assert 1 <= len(r["sugerencias"]) <= 3


def test_es_determinista():
    assert responder("¿qué significa Dice?") == responder("¿qué significa Dice?")


def test_pregunta_sin_sentido_no_inventa():
    r = responder("asdf qwer zxcv")
    assert r["tema"] == "no_entendido" and r["sugerencias"]


@pytest.mark.parametrize("pantalla", list(PANTALLAS))
def test_que_hago_aqui_responde_segun_la_pantalla(pantalla):
    nombre, tema = PANTALLAS[pantalla]
    r = responder("¿Qué hago aquí?", pantalla)
    assert r["tema"] == tema
    assert r["respuesta"].startswith(f"Estás en «{nombre}».")


def test_pantalla_desconocida_se_ignora():
    assert responder("¿Qué hago aquí?", "otra")["tema"] == "no_entendido"


# --- contexto del trabajo ---

def _ctx(**cambios):
    datos = dict(id_trabajo=7, codigo="EST-0007", estado="completado", etapas=ETAPAS_OK,
                 dice=0.874, iou=0.776, cortes=20)
    datos.update(cambios)
    return ContextoTrabajo(**datos)


def test_contexto_dice_del_trabajo():
    r = MotorReglas().responder("¿Qué Dice obtuvo mi trabajo?", "roi", _ctx())
    assert r["tema"] == "ctx_metricas"
    assert "0.874" in r["respuesta"] and "0.776" in r["respuesta"] and "EST-0007" in r["respuesta"]


def test_contexto_sin_referencia_explica_por_que_no_hay_dice():
    r = responder("¿cuál es mi Dice?", "roi", _ctx(dice=None, iou=None))
    assert r["tema"] == "ctx_metricas" and "sin máscara de referencia" in r["respuesta"]


def test_contexto_cortes():
    r = responder("¿Cuántos cortes tiene mi estudio?", "roi", _ctx())
    assert r["tema"] == "ctx_cortes" and "20 cortes" in r["respuesta"]


def test_contexto_fallido_da_etapa_y_mensaje():
    ctx = _ctx(estado="fallido", dice=None, iou=None, cortes=None, etapa_fallida="segmentación",
               mensaje_error="Falla de prueba.")
    r = responder("¿Por qué falló mi trabajo?", "estado", ctx)
    assert r["tema"] == "ctx_falla"
    assert "«segmentación»" in r["respuesta"] and "Falla de prueba." in r["respuesta"]
    assert "Procesar de nuevo" in r["respuesta"]


def test_contexto_estado_en_proceso():
    etapas = (("control de calidad", "completado"), ("preparación", "en proceso"))
    r = responder("¿Cómo va mi estudio?", "estado", _ctx(estado="en proceso", etapas=etapas, dice=None,
                                                        iou=None, cortes=None))
    assert r["tema"] == "ctx_estado"
    assert "preparación (en proceso)" in r["respuesta"] and "se actualiza sola" in r["respuesta"]


def test_contexto_no_salta_el_filtro_clinico():
    assert responder("¿Mi Dice de 0.9 significa que estoy sano?", "roi", _ctx())["tema"] == "clinico"


def test_pregunta_general_con_contexto_usa_la_base():
    assert responder("¿Cómo oculto la máscara?", "roi", _ctx())["tema"] == "mostrar_mascara"
