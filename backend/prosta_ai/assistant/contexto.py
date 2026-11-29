"""Contexto opcional del trabajo del usuario para el asistente (CU06).

Solo datos que la aplicación ya muestra en pantalla: código anónimo, estado,
etapas, mensaje de error, Dice, IoU y número de cortes. Nunca la imagen ni sus
vóxeles, y nunca trabajos de otros usuarios (contrato, sección 1: «Propiedad»).
"""
import logging
from dataclasses import dataclass

import nibabel as nib
from sqlalchemy.orm import Session

from prosta_ai.api.vistas import num
from prosta_ai.constantes import COMPLETADO, EN_PROCESO, FALLIDO, PENDIENTE
from prosta_ai.models import Usuario
from prosta_ai.repositories import RepositorioTrabajos
from prosta_ai.storage import AlmacenamientoPrivado

log = logging.getLogger(__name__)


@dataclass(frozen=True)
class ContextoTrabajo:
    id_trabajo: int
    codigo: str
    estado: str
    etapas: tuple[tuple[str, str], ...]
    etapa_fallida: str | None = None
    mensaje_error: str | None = None
    dice: float | None = None
    iou: float | None = None
    cortes: int | None = None

    def resumen(self) -> str:
        """Texto breve para el proveedor LLM: los mismos datos que ve el usuario."""
        partes = [f"Trabajo {self.id_trabajo} del estudio {self.codigo}, estado «{self.estado}»."]
        if self.etapa_fallida:
            partes.append(f"Etapa fallida: «{self.etapa_fallida}». Mensaje: «{self.mensaje_error or ''}».")
        if self.dice is not None:
            partes.append(f"Dice {self.dice:.3f}, IoU {self.iou:.3f}.")
        if self.cortes:
            partes.append(f"{self.cortes} cortes axiales.")
        return " ".join(partes)


def _cortes(almacen: AlmacenamientoPrivado | None, ruta_imagen: str | None) -> int | None:
    """Cortes axiales del volumen usado, leídos de la cabecera (no se cargan los vóxeles)."""
    if almacen is None or not ruta_imagen:
        return None
    try:
        img = nib.load(str(almacen.absoluta(ruta_imagen)))
        # Mismo eje que el visor: el z de la orientación canónica (visualizacion.py)
        orientacion = nib.orientations.io_orientation(img.affine)
        eje = [i for i, (destino, _) in enumerate(orientacion) if int(destino) == 2][0]
        return int(img.shape[eje])
    except Exception:
        log.warning("No se pudo leer el número de cortes del trabajo", exc_info=True)
        return None


def cargar_contexto(
    db: Session, usuario: Usuario, id_trabajo: int, almacen: AlmacenamientoPrivado | None = None
) -> ContextoTrabajo | None:
    """Contexto del trabajo del usuario; None si no existe o es ajeno (la ruta responde 404)."""
    # Igual que en 4.7: un trabajo de otro usuario se trata como inexistente
    trabajo = RepositorioTrabajos(db).obtener_de_usuario(id_trabajo, usuario.id_usuario)
    if trabajo is None:
        return None
    resultado = trabajo.resultado if trabajo.estado == COMPLETADO else None
    return ContextoTrabajo(
        id_trabajo=trabajo.id_trabajo,
        codigo=trabajo.estudio.codigo_anonimo,
        estado=trabajo.estado,
        etapas=tuple((e.nombre, e.estado) for e in trabajo.etapas),
        etapa_fallida=trabajo.etapa_fallida,
        mensaje_error=trabajo.mensaje_error,
        dice=num(resultado.dice) if resultado else None,
        iou=num(resultado.iou) if resultado else None,
        cortes=_cortes(almacen, resultado.ruta_imagen) if resultado else None,
    )


# ------------------------------------------------------------------ respuestas con el contexto
_REFIERE = {"mi", "mis", "este", "esta", "ese", "esa", "trabajo", "estudio", "actual", "obtuve", "salio",
            "dio", "tengo", "tiene", "va"}
_CORTES = {"corte", "cortes"}
_METRICAS = {"dice", "iou", "metrica", "metricas"}
_FALLA = {"fallo", "falla", "fallido", "error", "errores", "porque"}
_ESTADO = {"estado", "va", "termino", "terminado", "listo", "avance", "progreso", "etapa", "etapas",
           "procesando", "pendiente"}


def intencion(palabras: set[str]) -> str | None:
    """Pregunta sobre el trabajo propio o None si es una duda general."""
    if not palabras & _REFIERE:
        return None
    if palabras & _CORTES and palabras & {"cuantos", "cuantas", "total", "numero", "tiene"}:
        return "cortes"
    if palabras & _METRICAS:
        return "metricas"
    if palabras & _FALLA:
        return "falla"
    if palabras & _ESTADO:
        return "estado"
    return None


def _siguiente_paso(ctx: ContextoTrabajo) -> str:
    if ctx.estado in (PENDIENTE, EN_PROCESO):
        return "La pantalla de estado se actualiza sola; espera a que termine."
    if ctx.estado == COMPLETADO:
        return "Pulsa «Ver resultado» para revisar la ROI corte a corte."
    if ctx.estado == FALLIDO:
        return "Revisa el mensaje y, si no habla del archivo, pulsa «Procesar de nuevo»."
    return ""


def responder_con_contexto(tipo: str, ctx: ContextoTrabajo) -> tuple[str, str]:
    """(tema, texto) con los datos del trabajo; ninguna interpretación de la imagen."""
    cabeza = f"Tu trabajo {ctx.id_trabajo} (estudio {ctx.codigo}) está «{ctx.estado}». "
    if tipo == "cortes":
        if ctx.cortes:
            return "ctx_cortes", (f"{cabeza}Su volumen tiene {ctx.cortes} cortes axiales; recórrelos con "
                                  "el deslizador del visor en «Ver resultado».")
        return "ctx_cortes", cabeza + "Los cortes se ven cuando el procesamiento termina. " + _siguiente_paso(ctx)
    if tipo == "metricas":
        if ctx.dice is not None:
            return "ctx_metricas", (f"{cabeza}Obtuvo Dice {ctx.dice:.3f} e IoU {ctx.iou:.3f}: miden cuánto "
                                    "coincide la ROI con tu máscara de referencia, de 0 a 1. Solo comparan "
                                    "dos máscaras.")
        if ctx.estado == COMPLETADO:
            return "ctx_metricas", (cabeza + "No tiene Dice ni IoU porque el estudio se cargó sin máscara "
                                    "de referencia. Si quieres esas métricas, vuelve a cargarlo con ella.")
        return "ctx_metricas", cabeza + "Dice e IoU se calculan en la última etapa. " + _siguiente_paso(ctx)
    if tipo == "falla" and ctx.estado == FALLIDO:
        return "ctx_falla", (f"{cabeza}Falló en la etapa «{ctx.etapa_fallida}» con el mensaje "
                             f"«{ctx.mensaje_error}». " + _siguiente_paso(ctx))
    etapas = ", ".join(f"{n} ({e})" for n, e in ctx.etapas)
    return "ctx_estado", f"{cabeza}Etapas: {etapas}. " + _siguiente_paso(ctx)
