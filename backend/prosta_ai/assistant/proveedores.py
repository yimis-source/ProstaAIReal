"""Proveedores de respuesta del asistente (CU06).

`reglas` (por defecto) responde solo con el motor determinista. `ollama` pide
la redacción a un modelo local de Ollama, siempre detrás de los dos filtros:
la pregunta clínica nunca llega al modelo y una respuesta con lenguaje clínico
se reemplaza por el rechazo fijo. Si Ollama falla, responde el motor por reglas.

Se elige con PROSTA_ASISTENTE_PROVEEDOR=reglas|ollama y PROSTA_OLLAMA_URL.
"""
import logging
from typing import Protocol

import httpx

from .contexto import ContextoTrabajo
from .conocimiento import PANTALLAS
from .filtro import es_clinica
from .motor import MotorReglas, rechazo

log = logging.getLogger(__name__)

MAX_RESPUESTA = 1500  # caracteres; lo que pase se corta

PROMPT_SISTEMA = (
    "Eres el asistente de orientación de Prosta-AI, una aplicación web académica de segmentación de "
    "próstata en resonancias de prueba. Tu única función es explicar cómo usar la aplicación: acceso, "
    "carga de estudios, procesamiento, visor de la ROI, Dice e IoU como medidas de coincidencia entre "
    "máscaras, «Mis estudios» y mensajes de error. Reglas: responde en español, breve y en segunda "
    "persona; usa solo la información de referencia que se te da; no hables de salud, diagnóstico, "
    "tratamiento ni interpretes imágenes; no tomes decisiones ni prometas acciones: el usuario hace "
    "todo desde la interfaz. Si la pregunta sale de ese alcance, dilo y ofrece ayuda con el uso."
)


class ProveedorLLM(Protocol):
    nombre: str

    def generar(self, sistema: str, mensaje: str) -> str:
        """Texto de respuesta; lanza una excepción si no puede responder."""


class ProveedorOllama:
    nombre = "ollama"

    def __init__(self, url: str, modelo: str, timeout_s: float = 20.0,
                 transporte: httpx.BaseTransport | None = None):
        self.url = url.rstrip("/")
        self.modelo = modelo
        self.timeout_s = timeout_s
        self.transporte = transporte  # las pruebas pasan un httpx.MockTransport

    def generar(self, sistema: str, mensaje: str) -> str:
        with httpx.Client(timeout=self.timeout_s, transport=self.transporte) as cliente:
            r = cliente.post(f"{self.url}/api/generate", json={
                "model": self.modelo, "system": sistema, "prompt": mensaje,
                "stream": False, "options": {"temperature": 0},
            })
            r.raise_for_status()
            texto = str(r.json().get("response", "")).strip()
        if not texto:
            raise ValueError("Respuesta vacía del modelo")
        return texto


def _mensaje(pregunta: str, pantalla: str | None, contexto: ContextoTrabajo | None, base: dict) -> str:
    partes = []
    if pantalla in PANTALLAS:
        partes.append(f"Pantalla actual: «{PANTALLAS[pantalla][0]}».")
    if contexto is not None:
        partes.append(f"Datos del trabajo abierto: {contexto.resumen()}")
    partes.append(f"Información de referencia:\n{base['respuesta']}")
    partes.append(f"Pregunta del usuario: {pregunta}")
    return "\n\n".join(partes)


class Asistente:
    """Une el motor por reglas y, si hay, un proveedor LLM con sus filtros."""

    def __init__(self, llm: ProveedorLLM | None = None, motor: MotorReglas | None = None):
        self.llm = llm
        self.motor = motor or MotorReglas()

    def responder(self, pregunta: str, pantalla: str | None = None,
                  contexto: ContextoTrabajo | None = None) -> dict:
        base = self.motor.responder(pregunta, pantalla, contexto)
        # Filtro de entrada: una pregunta clínica nunca llega al modelo
        if self.llm is None or base["tema"] == "clinico":
            return base
        try:
            texto = self.llm.generar(PROMPT_SISTEMA, _mensaje(pregunta, pantalla, contexto, base))
        except Exception:
            log.warning("El proveedor %s no respondió; responde el motor por reglas", self.llm.nombre,
                        exc_info=True)
            return base
        # Filtro de salida: lenguaje clínico → rechazo fijo
        if es_clinica(texto):
            log.warning("Respuesta del proveedor %s reemplazada por el filtro clínico", self.llm.nombre)
            return rechazo()
        return {**base, "respuesta": texto[:MAX_RESPUESTA], "fuente": "llm"}


def crear_asistente(settings) -> Asistente:
    if settings.asistente_proveedor == "ollama":
        return Asistente(ProveedorOllama(settings.ollama_url, settings.ollama_modelo, settings.ollama_timeout_s))
    return Asistente()
