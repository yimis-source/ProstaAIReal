"""CU03 y CU04: estado de un trabajo (contrato 4.7), su resultado (4.8), sus cortes (4.9), la malla 3D
y la exportación del resultado en .zip (4.13)."""
import json
import zipfile
from io import BytesIO
from typing import Literal

from fastapi import APIRouter, Depends, HTTPException, Query, Request
from fastapi.responses import Response
from sqlalchemy.orm import Session

from prosta_ai.api.deps import almacenamiento, sesion, usuario_actual
from prosta_ai.api.vistas import detalle_trabajo, num
from prosta_ai.api.volumenes import CacheMallas, CacheVolumenes
from prosta_ai.constantes import AVISO_EXPERIMENTAL, COMPLETADO
from prosta_ai.models import Resultado, Trabajo, Usuario
from prosta_ai.pipeline.visualizacion import (
    ImageSliceRenderer, MaskSliceRenderer, SliceRenderer, VolumenCortes,
)
from prosta_ai.repositories import RepositorioResultados, RepositorioTrabajos
from prosta_ai.storage import AlmacenamientoPrivado

router = APIRouter(prefix="/trabajos", tags=["trabajos"])

MSG_NO_ENCONTRADO = "Trabajo no encontrado."
MSG_SIN_RESULTADO = "El trabajo no tiene resultado disponible."
MSG_SIN_MASCARA = "El resultado no tiene máscara."

# Strategy de visualizacion.py: la capa elige el renderizador
RENDERIZADORES: dict[str, SliceRenderer] = {
    "imagen": ImageSliceRenderer(),
    "mascara": MaskSliceRenderer(),
}


def _trabajo_o_404(db: Session, id_trabajo: int, usuario: Usuario) -> Trabajo:
    trabajo = RepositorioTrabajos(db).obtener_de_usuario(id_trabajo, usuario.id_usuario)
    if trabajo is None:
        # Ajeno o inexistente: misma respuesta
        raise HTTPException(404, MSG_NO_ENCONTRADO)
    return trabajo


def _cache(request: Request) -> CacheVolumenes:
    app = request.app
    if not hasattr(app.state, "cache_volumenes"):
        app.state.cache_volumenes = CacheVolumenes()
    return app.state.cache_volumenes


def _cache_mallas(request: Request) -> CacheMallas:
    app = request.app
    if not hasattr(app.state, "cache_mallas"):
        app.state.cache_mallas = CacheMallas()
    return app.state.cache_mallas


def _volumen(
    db: Session, trabajo: Trabajo, almacen: AlmacenamientoPrivado, cache: CacheVolumenes
) -> tuple[Resultado, VolumenCortes]:
    """Resultado y volumen usado (con su máscara); 404 si el trabajo no está completado."""
    resultado = RepositorioResultados(db).del_trabajo(trabajo.id_trabajo)
    if trabajo.estado != COMPLETADO or resultado is None or not resultado.ruta_imagen:
        raise HTTPException(404, MSG_SIN_RESULTADO)
    ruta_imagen = almacen.absoluta(resultado.ruta_imagen)
    ruta_mascara = almacen.absoluta(resultado.ruta_mascara)
    if not ruta_imagen.exists():
        raise HTTPException(404, MSG_SIN_RESULTADO)
    return resultado, cache.obtener(trabajo.id_trabajo, ruta_imagen, ruta_mascara)


@router.get("/{id_trabajo}")
def estado(
    id_trabajo: int, db: Session = Depends(sesion), usuario: Usuario = Depends(usuario_actual)
) -> dict:
    trabajo = _trabajo_o_404(db, id_trabajo, usuario)
    return detalle_trabajo(trabajo, trabajo.estudio.codigo_anonimo)


@router.get("/{id_trabajo}/resultado")
def resultado(
    id_trabajo: int, request: Request, db: Session = Depends(sesion),
    almacen: AlmacenamientoPrivado = Depends(almacenamiento),
    usuario: Usuario = Depends(usuario_actual),
) -> dict:
    trabajo = _trabajo_o_404(db, id_trabajo, usuario)
    res, vol = _volumen(db, trabajo, almacen, _cache(request))
    return {
        "id_trabajo": trabajo.id_trabajo,
        "codigo": trabajo.estudio.codigo_anonimo,
        "dice": num(res.dice),
        "iou": num(res.iou),
        "tiempo_total_s": num(res.tiempo_total_s),
        "modelo": {"nombre": trabajo.modelo.nombre, "version": trabajo.modelo.version},
        "cortes": vol.cortes,
        "forma": list(vol.forma),
        "aviso": AVISO_EXPERIMENTAL,
    }


def _png(imagen) -> bytes:
    buf = BytesIO()
    imagen.save(buf, format="PNG")
    return buf.getvalue()


@router.get("/{id_trabajo}/corte/{indice}")
def corte(
    id_trabajo: int, indice: int, request: Request,
    capa: Literal["imagen", "mascara"] = Query("imagen"),
    db: Session = Depends(sesion), almacen: AlmacenamientoPrivado = Depends(almacenamiento),
    usuario: Usuario = Depends(usuario_actual),
) -> Response:
    """Corte axial en PNG: `imagen` en gris; `mascara` RGBA con fondo transparente."""
    trabajo = _trabajo_o_404(db, id_trabajo, usuario)
    _, vol = _volumen(db, trabajo, almacen, _cache(request))
    if not 0 <= indice < vol.cortes:
        raise HTTPException(422, f"El corte debe estar entre 0 y {vol.cortes - 1}.")
    if capa == "mascara" and vol.mascara is None:
        raise HTTPException(404, MSG_SIN_MASCARA)
    png = _png(RENDERIZADORES[capa].render(vol, indice))
    return Response(png, media_type="image/png", headers={"Cache-Control": "private, max-age=300"})


@router.get("/{id_trabajo}/malla")
def malla(
    id_trabajo: int, request: Request, db: Session = Depends(sesion),
    almacen: AlmacenamientoPrivado = Depends(almacenamiento),
    usuario: Usuario = Depends(usuario_actual),
) -> Response:
    """Superficie de la máscara para el visor 3D: vértices en mm (RAS) y caras triangulares."""
    trabajo = _trabajo_o_404(db, id_trabajo, usuario)
    res = RepositorioResultados(db).del_trabajo(trabajo.id_trabajo)
    if trabajo.estado != COMPLETADO or res is None:
        raise HTTPException(404, MSG_SIN_RESULTADO)
    if not res.ruta_mascara or not almacen.absoluta(res.ruta_mascara).exists():
        raise HTTPException(404, MSG_SIN_MASCARA)
    cuerpo = _cache_mallas(request).obtener(trabajo.id_trabajo, almacen.absoluta(res.ruta_mascara))
    return Response(cuerpo, media_type="application/json", headers={"Cache-Control": "private, max-age=300"})


# Nombres dentro del .zip: nunca el nombre original del archivo cargado
ZIP_MASCARA = "mascara_roi.nii.gz"
ZIP_IMAGEN = "imagen_roi.png"
ZIP_RESUMEN = "resultado.json"


def _resumen(trabajo: Trabajo, res: Resultado) -> dict:
    """resultado.json: solo datos del procesamiento, ninguno del usuario."""
    return {
        "codigo": trabajo.estudio.codigo_anonimo,
        "id_trabajo": trabajo.id_trabajo,
        "modelo": {"nombre": trabajo.modelo.nombre, "version": trabajo.modelo.version},
        "dice": num(res.dice),
        "iou": num(res.iou),
        "tiempo_total_s": num(res.tiempo_total_s),
        "etapas": [{"nombre": e.nombre, "duracion_s": num(e.duracion_s)} for e in trabajo.etapas],
        "archivos": {
            "mascara": f"{ZIP_MASCARA}: ROI en la rejilla de la imagen original (misma forma y afín)",
            "imagen": f"{ZIP_IMAGEN}: corte representativo con la ROI superpuesta y el aviso",
        },
        "aviso": AVISO_EXPERIMENTAL,
    }


@router.get("/{id_trabajo}/exportar")
def exportar(
    id_trabajo: int, db: Session = Depends(sesion),
    almacen: AlmacenamientoPrivado = Depends(almacenamiento),
    usuario: Usuario = Depends(usuario_actual),
) -> Response:
    """Resultado en .zip: máscara de la ROI en NIfTI, imagen de la ROI con el aviso y resumen."""
    trabajo = RepositorioTrabajos(db).obtener(id_trabajo)
    if trabajo is None:
        raise HTTPException(404, MSG_NO_ENCONTRADO)
    res = RepositorioResultados(db).del_trabajo(trabajo.id_trabajo)
    if trabajo.estado != COMPLETADO or res is None or not res.ruta_mascara or not res.ruta_roi:
        raise HTTPException(404, MSG_SIN_RESULTADO)
    mascara, imagen = almacen.absoluta(res.ruta_mascara), almacen.absoluta(res.ruta_roi)
    if not mascara.exists() or not imagen.exists():
        raise HTTPException(404, MSG_SIN_RESULTADO)
    buf = BytesIO()
    with zipfile.ZipFile(buf, "w", compression=zipfile.ZIP_DEFLATED) as z:
        z.write(mascara, ZIP_MASCARA)
        z.write(imagen, ZIP_IMAGEN)
        z.writestr(ZIP_RESUMEN, json.dumps(_resumen(trabajo, res), ensure_ascii=False, indent=2))
    nombre = f"{trabajo.estudio.codigo_anonimo}_trabajo-{trabajo.id_trabajo}.zip"
    return Response(
        buf.getvalue(), media_type="application/zip",
        headers={"Content-Disposition": f'attachment; filename="{nombre}"', "Cache-Control": "private, no-store"},
    )
