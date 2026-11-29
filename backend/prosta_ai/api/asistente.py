"""CU06 (RF-20 a RF-22): asistente de orientación sobre el uso de la aplicación (contrato 4.11).

Solo lee: no crea, cambia ni borra nada del usuario. Con `id_trabajo` usa los
datos de ese trabajo, que debe ser del usuario (si no, 404 como en 4.7).
"""
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Request
from pydantic import BaseModel, StringConstraints
from sqlalchemy.orm import Session

from prosta_ai.api.deps import almacenamiento, sesion, usuario_actual
from prosta_ai.assistant import Asistente, cargar_contexto, crear_asistente
from prosta_ai.models import Usuario
from prosta_ai.storage import AlmacenamientoPrivado

router = APIRouter(prefix="/asistente", tags=["asistente"])

MAX_PREGUNTA = 500
MSG_NO_ENCONTRADO = "Trabajo no encontrado."


class PreguntaEntrada(BaseModel):
    pregunta: Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=MAX_PREGUNTA)]
    # Pantalla actual según la ruta de la interfaz; una desconocida se ignora
    pantalla: Annotated[str, StringConstraints(max_length=30)] | None = None
    id_trabajo: int | None = None


def asistente(request: Request) -> Asistente:
    """Uno por aplicación, según PROSTA_ASISTENTE_PROVEEDOR."""
    app = request.app
    if not hasattr(app.state, "asistente"):
        app.state.asistente = crear_asistente(app.state.settings)
    return app.state.asistente


@router.post("")
def preguntar(
    datos: PreguntaEntrada,
    db: Session = Depends(sesion),
    usuario: Usuario = Depends(usuario_actual),
    almacen: AlmacenamientoPrivado = Depends(almacenamiento),
    motor: Asistente = Depends(asistente),
) -> dict:
    contexto = None
    if datos.id_trabajo is not None:
        contexto = cargar_contexto(db, usuario, datos.id_trabajo, almacen)
        if contexto is None:
            raise HTTPException(404, MSG_NO_ENCONTRADO)
    return motor.responder(datos.pregunta, datos.pantalla, contexto)
