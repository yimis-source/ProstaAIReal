"""CU06 (RF-20 a RF-22): asistente de orientación sobre el uso de la aplicación.

Solo orienta: no toma decisiones, no cambia datos y no genera contenido clínico.
"""
from .contexto import ContextoTrabajo, cargar_contexto
from .filtro import RESPUESTA_RECHAZO, es_clinica, normalizar
from .motor import MotorReglas, responder
from .proveedores import Asistente, ProveedorOllama, crear_asistente

__all__ = [
    "Asistente", "ContextoTrabajo", "MotorReglas", "ProveedorOllama", "RESPUESTA_RECHAZO",
    "cargar_contexto", "crear_asistente", "es_clinica", "normalizar", "responder",
]
