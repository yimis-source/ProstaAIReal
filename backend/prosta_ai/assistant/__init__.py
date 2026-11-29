"""CU06 (RF-20 a RF-22): asistente de orientación sobre el uso de la aplicación.

Solo orienta: no toma decisiones, no cambia datos y no genera contenido clínico.
"""
from .filtro import RESPUESTA_RECHAZO, es_clinica, normalizar
from .motor import MotorReglas, responder

__all__ = ["MotorReglas", "RESPUESTA_RECHAZO", "es_clinica", "normalizar", "responder"]
