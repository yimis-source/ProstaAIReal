"""D-REN-01: mientras se procesa una carga, la API sigue contestando las demás peticiones."""
import asyncio
import time

import httpx

from prosta_ai.api import admision, estudios

from apoyo_api import nifti

DEMORA_S = 1.0
MAXIMO_SALUD_S = 0.3
INTERVALO_S = 0.05


def _con_demora(funcion):
    def lenta(*args, **kwargs):
        # Trabajo síncrono que tarda, como limpiar y comprimir un estudio grande
        time.sleep(DEMORA_S)
        return funcion(*args, **kwargs)
    return lenta


async def _carga_y_salud(app, cab) -> tuple[httpx.Response, list[int], float]:
    """Pide /api/salud cada 50 ms mientras dura la carga; da la mayor espera de una respuesta."""
    transporte = httpx.ASGITransport(app=app)
    async with httpx.AsyncClient(transport=transporte, base_url="http://prueba") as cliente:
        carga = asyncio.create_task(cliente.post(
            "/api/estudios", headers=cab,
            files=[("archivos", ("estudio.nii.gz", nifti()))],
        ))
        estados, mayor = [], 0.0
        while not carga.done():
            inicio = time.perf_counter()
            await asyncio.sleep(INTERVALO_S)
            estados.append((await cliente.get("/api/salud")).status_code)
            # Lo que pasó de más sobre el intervalo es lo que la API tardó en atender
            mayor = max(mayor, time.perf_counter() - inicio - INTERVALO_S)
        return await carga, estados, mayor


def test_salud_responde_mientras_se_guarda_un_estudio(entorno, monkeypatch):
    cab = entorno.cabeceras()
    monkeypatch.setattr(estudios, "limpiar_cabecera", _con_demora(admision.limpiar_cabecera))
    carga, estados, demora_salud = asyncio.run(_carga_y_salud(entorno.app, cab))
    assert carga.status_code == 201, carga.text
    assert estados and set(estados) == {200}
    assert demora_salud < MAXIMO_SALUD_S, f"/api/salud tardó {demora_salud:.2f} s"
