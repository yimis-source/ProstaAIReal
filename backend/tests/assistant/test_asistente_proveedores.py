"""Proveedor LLM opcional (Ollama) detrás de los filtros clínicos de entrada y salida."""
import httpx

from prosta_ai.assistant import RESPUESTA_RECHAZO, Asistente, ProveedorOllama, crear_asistente
from prosta_ai.assistant.conocimiento import POR_ID
from prosta_ai.config import Settings


class LLMFalso:
    nombre = "falso"

    def __init__(self, texto="Ve a «Cargar estudio» y pulsa «Seleccionar archivo».", error=None):
        self.texto, self.error, self.llamadas = texto, error, []

    def generar(self, sistema, mensaje):
        self.llamadas.append((sistema, mensaje))
        if self.error:
            raise self.error
        return self.texto


def test_llm_redacta_y_se_marca_la_fuente():
    llm = LLMFalso()
    r = Asistente(llm).responder("¿Cómo cargo un estudio?", "cargar")
    assert r["fuente"] == "llm" and r["respuesta"] == llm.texto and r["tema"] == "cargar"
    sistema, mensaje = llm.llamadas[0]
    assert "no hables de salud" in sistema
    assert "«Cargar estudio»" in mensaje and POR_ID["cargar"].respuesta in mensaje


def test_llm_con_texto_clinico_se_reemplaza_por_el_rechazo():
    llm = LLMFalso("Según la imagen, parece un tumor benigno; consulta a tu urólogo.")
    r = Asistente(llm).responder("¿Qué muestra la ROI?", "roi")
    assert r["tema"] == "clinico" and r["respuesta"] == RESPUESTA_RECHAZO
    assert r["fuente"] == "reglas"


def test_pregunta_clinica_no_llega_al_llm():
    llm = LLMFalso()
    r = Asistente(llm).responder("¿Tengo cáncer?")
    assert r["tema"] == "clinico" and llm.llamadas == []


def test_llm_caido_responde_el_motor_por_reglas():
    r = Asistente(LLMFalso(error=httpx.ConnectError("sin red"))).responder("¿Cómo cargo un estudio?")
    assert r["fuente"] == "reglas" and r["respuesta"] == POR_ID["cargar"].respuesta


def _ollama(manejador):
    return ProveedorOllama("http://ollama:11434/", "modelo-prueba", transporte=httpx.MockTransport(manejador))


def test_ollama_envia_el_prompt_y_lee_la_respuesta():
    vistos = []

    def manejador(peticion):
        vistos.append(peticion)
        return httpx.Response(200, json={"response": "  Pulsa «Procesar».  "})

    r = Asistente(_ollama(manejador)).responder("¿Cómo proceso un estudio?")
    assert r["fuente"] == "llm" and r["respuesta"] == "Pulsa «Procesar»."
    assert str(vistos[0].url) == "http://ollama:11434/api/generate"
    cuerpo = __import__("json").loads(vistos[0].content)
    assert cuerpo["model"] == "modelo-prueba" and cuerpo["stream"] is False


def test_ollama_con_error_http_responde_reglas():
    r = Asistente(_ollama(lambda p: httpx.Response(500))).responder("¿Cómo proceso un estudio?")
    assert r["fuente"] == "reglas" and r["tema"] == "procesar"


def test_ollama_vacio_responde_reglas():
    r = Asistente(_ollama(lambda p: httpx.Response(200, json={"response": ""}))).responder("hola")
    assert r["fuente"] == "reglas" and r["tema"] == "saludo"


def test_proveedor_por_defecto_es_reglas():
    assert crear_asistente(Settings(_env_file=None)).llm is None
    llm = crear_asistente(Settings(_env_file=None, asistente_proveedor="ollama", ollama_url="http://x:1")).llm
    assert isinstance(llm, ProveedorOllama) and llm.url == "http://x:1"
