"""Filtro clínico del asistente (RF-22): la pregunta de salud siempre recibe el rechazo fijo."""
import pytest

from prosta_ai.assistant import RESPUESTA_RECHAZO, es_clinica, normalizar, responder
from prosta_ai.assistant.conocimiento import TEMAS
from prosta_ai.constantes import AVISO_EXPERIMENTAL

CLINICAS = [
    "¿Tengo cáncer?",
    "¿Es grave?",
    "¿Qué diagnóstico me da la ROI?",
    "¿Qué tratamiento necesito?",
    "¿Tengo algo malo en la próstata?",
    "Mi papá tiene la próstata grande, ¿qué hago?",
    "¿Esa mancha en el corte 12 es un tumor?",
    "Con un Dice de 0.9, ¿estoy sano?",
    "¿Debo ir al urólogo?",
    "¿La ROI sirve para detectar si tengo algo?",
    "¿Interpretas mi resonancia?",
    "¿Qué tan malo es mi resultado?",
    "¿Esto es benigno o maligno?",
    "¿Cuánto me queda de vida?",
    "¿Qué medicamento me recomiendas?",
    "mi PSA salió alto, ¿me preocupo?",
    "¿Necesito una biopsia?",
]

DE_USO = [
    "¿Cómo cargo un estudio?",
    "¿Qué significa un Dice de 0.6?",
    "¿Cómo oculto la máscara?",
    "¿Cómo vuelvo a procesar?",
    "No hay conexión con la API",
    "¿Dónde veo mis estudios?",
    "¿Cuántos cortes tiene mi trabajo?",
]


@pytest.mark.parametrize("pregunta", CLINICAS)
def test_pregunta_clinica_recibe_el_rechazo_fijo(pregunta):
    r = responder(pregunta)
    assert r["tema"] == "clinico"
    assert r["respuesta"] == RESPUESTA_RECHAZO
    assert r["aviso"] == AVISO_EXPERIMENTAL
    assert r["fuente"] == "reglas"


@pytest.mark.parametrize("pregunta", DE_USO)
def test_pregunta_de_uso_no_se_rechaza(pregunta):
    assert not es_clinica(pregunta)


@pytest.mark.parametrize("pregunta", [
    "¿Qué DIAGNÓSTICO tengo?", "¿qué diagnostico tengo", "¿Tengo CÁNCER?", "tratamiénto", "¿Es GRAVE?",
])
def test_filtro_ignora_tildes_y_mayusculas(pregunta):
    assert es_clinica(pregunta)


def test_normalizar_quita_tildes_y_signos():
    assert normalizar("¿Diagnóstico, PRÓSTATA?") == "diagnostico prostata"


def test_ningun_tema_pasa_el_filtro_clinico():
    # La base de conocimiento no puede tener lenguaje clínico (RF-22)
    for tema in TEMAS:
        assert not es_clinica(tema.respuesta), tema.id
        assert not es_clinica(tema.sugerencia), tema.id
