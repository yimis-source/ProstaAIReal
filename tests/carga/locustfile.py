"""Prueba de carga de la API de Prosta-AI con Locust (tarea 1815).

Dos tipos de usuario:

- `UsuarioProcesa` hace el recorrido de `scripts/medir_rr01_api.py`: verifica el
  alias y accede con uno al azar (primer acceso), carga uno de los 5 casos del
  conjunto de prueba de MSD Task05 con su máscara de referencia
  (`POST /api/estudios`), pulsa «Procesar», consulta el trabajo cada 2 s (como la
  interfaz) hasta `completado` o `fallido`, pide `/resultado` y 5 cortes. Registra
  una métrica propia, «procesar→completado», desde que pulsa «Procesar» hasta que
  el trabajo queda en un estado final.
- `UsuarioNavega` solo navega: historial, detalle de un estudio y cortes del
  último trabajo completado. Usa la cuenta de `PROSTA_CARGA_ALIAS` y
  `PROSTA_CARGA_CONTRASENA` si se dan; si no, entra con una de las cuentas que ya
  terminaron un procesamiento en este mismo proceso de Locust y, mientras no haya
  ninguna, recorre el historial de una cuenta propia vacía.

Variables de entorno (opcionales):

- `PROSTA_CARGA_IMAGENES`, `PROSTA_CARGA_ETIQUETAS`: carpetas `imagesTr` y
  `labelsTr` de MSD Task05.
- `PROSTA_CARGA_CASOS`: casos separados por comas (por defecto, los 5 de prueba).
- `PROSTA_CARGA_ESPERA_MAX_S`: espera máxima por trabajo (900 s).

Los archivos se suben con nombres genéricos y el script no copia datos.
Uso académico y experimental; no es un diagnóstico.
"""
from __future__ import annotations

import os
import random
import secrets
import time
from pathlib import Path

from locust import HttpUser, between, events, task

TASK05 = Path("/home/yimis/Desktop/code/university-projects/prosta-ai/prostaAI/datos/Task05_Prostate")
IMAGENES = Path(os.environ.get("PROSTA_CARGA_IMAGENES", TASK05 / "imagesTr"))
ETIQUETAS = Path(os.environ.get("PROSTA_CARGA_ETIQUETAS", TASK05 / "labelsTr"))
CASOS = [c.strip() for c in os.environ.get(
    "PROSTA_CARGA_CASOS", "prostate_13,prostate_17,prostate_28,prostate_34,prostate_44").split(",")
    if c.strip()]
ESPERA_MAX_S = float(os.environ.get("PROSTA_CARGA_ESPERA_MAX_S", "900"))
INTERVALO_S = 2.0  # la interfaz consulta el estado cada 2 s
TERMINALES = ("completado", "fallido")
N_CORTES = 5
METRICA = "procesar→completado"

# Cuentas con al menos un trabajo completado (solo dentro de este proceso de Locust)
CUENTAS_CON_RESULTADO: list[tuple[str, str]] = []


@events.test_start.add_listener
def _comprobar_casos(environment, **_):
    faltan = [str(r) for c in CASOS for r in (IMAGENES / f"{c}.nii.gz", ETIQUETAS / f"{c}.nii.gz")
              if not r.is_file()]
    if faltan:
        raise FileNotFoundError("Faltan archivos de los casos: " + ", ".join(faltan))


def _indices(cortes: int, n: int = N_CORTES) -> list[int]:
    """n cortes repartidos en el volumen, sin los extremos."""
    if cortes <= n:
        return list(range(cortes))
    return [round(cortes * (i + 1) / (n + 1)) for i in range(n)]


class _Base(HttpUser):
    abstract = True
    cab: dict[str, str] = {}

    def acceder(self, alias: str, contrasena: str, primer_acceso: bool) -> bool:
        with self.client.post("/api/acceso/verificar", json={"alias": alias},
                              name="/api/acceso/verificar", catch_response=True) as r:
            if r.status_code != 200:
                r.failure(f"HTTP {r.status_code}")
                return False
            if r.json().get("existe") == primer_acceso:
                r.failure("El alias no está en el estado esperado.")
                return False
        cuerpo = {"alias": alias, "contrasena": contrasena}
        if primer_acceso:
            cuerpo["confirmacion"] = contrasena
        with self.client.post("/api/acceso", json=cuerpo, name="/api/acceso", catch_response=True) as r:
            if r.status_code != 200:
                r.failure(f"HTTP {r.status_code}")
                return False
            self.cab = {"Authorization": f"Bearer {r.json()['token']}"}
        return True

    def cuenta_nueva(self) -> tuple[str, str] | None:
        alias, contrasena = f"carga_{secrets.token_hex(6)}", secrets.token_urlsafe(12)
        return (alias, contrasena) if self.acceder(alias, contrasena, primer_acceso=True) else None

    def cortes(self, id_trabajo: int, total: int) -> None:
        for i in _indices(total):
            self.client.get(f"/api/trabajos/{id_trabajo}/corte/{i}", headers=self.cab,
                            name="/api/trabajos/[id]/corte/[i]")


class UsuarioProcesa(_Base):
    """Carga, procesa y revisa el resultado de un caso, una y otra vez."""

    weight = 1
    wait_time = between(1, 3)

    def on_start(self):
        self.cuenta = self.cuenta_nueva()
        self.con_resultado = False

    @task
    def procesar_caso(self):
        if self.cuenta is None:
            self.cuenta = self.cuenta_nueva()
            return
        caso = random.choice(CASOS)
        with open(IMAGENES / f"{caso}.nii.gz", "rb") as fi, open(ETIQUETAS / f"{caso}.nii.gz", "rb") as fm:
            archivos = {"archivos": ("imagen.nii.gz", fi, "application/gzip"),
                        "referencia": ("referencia.nii.gz", fm, "application/gzip")}
            with self.client.post("/api/estudios", files=archivos, headers=self.cab,
                                  name="/api/estudios (carga)", catch_response=True) as r:
                if r.status_code != 201:
                    r.failure(f"HTTP {r.status_code}")
                    return
                id_estudio = r.json()["id"]

        with self.client.post(f"/api/estudios/{id_estudio}/procesar", headers=self.cab,
                              name="/api/estudios/[id]/procesar", catch_response=True) as r:
            if r.status_code != 201:
                r.failure(f"HTTP {r.status_code}")
                return
            trabajo = r.json()
        t0 = time.perf_counter()
        id_trabajo = trabajo["id"]
        while trabajo["estado"] not in TERMINALES:
            if time.perf_counter() - t0 > ESPERA_MAX_S:
                self._metrica(t0, RuntimeError(f"Sin terminar en {ESPERA_MAX_S:.0f} s"))
                return
            time.sleep(INTERVALO_S)  # Locust cambia time.sleep por la versión de gevent
            r = self.client.get(f"/api/trabajos/{id_trabajo}", headers=self.cab, name="/api/trabajos/[id]")
            if r.status_code != 200:
                continue
            trabajo = r.json()
        if trabajo["estado"] == "fallido":
            self._metrica(t0, RuntimeError(f"Trabajo fallido en «{trabajo.get('etapa_fallida')}»"))
            return
        self._metrica(t0, None)

        r = self.client.get(f"/api/trabajos/{id_trabajo}/resultado", headers=self.cab,
                            name="/api/trabajos/[id]/resultado")
        if r.status_code == 200:
            self.cortes(id_trabajo, r.json()["cortes"])
            if not self.con_resultado:
                self.con_resultado = True
                CUENTAS_CON_RESULTADO.append(self.cuenta)

    def _metrica(self, t0: float, error: Exception | None) -> None:
        events.request.fire(request_type="CU04", name=METRICA,
                            response_time=(time.perf_counter() - t0) * 1000,
                            response_length=0, exception=error, context={})


class UsuarioNavega(_Base):
    """Solo consulta: historial, detalle y cortes del último trabajo completado."""

    weight = 1
    wait_time = between(2, 5)

    def on_start(self):
        self.de_pool = False
        alias, contrasena = os.environ.get("PROSTA_CARGA_ALIAS"), os.environ.get("PROSTA_CARGA_CONTRASENA")
        if alias and contrasena:
            self.de_pool = self.acceder(alias, contrasena, primer_acceso=False)
        else:
            self.cuenta_nueva()

    @task
    def navegar(self):
        if not self.de_pool and CUENTAS_CON_RESULTADO:
            self.de_pool = self.acceder(*random.choice(CUENTAS_CON_RESULTADO), primer_acceso=False)
        r = self.client.get("/api/estudios", headers=self.cab, name="/api/estudios (historial)")
        if r.status_code != 200:
            return
        completados = [e for e in r.json() if e.get("estado") == "completado" and e.get("id_ultimo_trabajo")]
        if not completados:
            return
        estudio = random.choice(completados)
        self.client.get(f"/api/estudios/{estudio['id']}", headers=self.cab, name="/api/estudios/[id]")
        id_trabajo = estudio["id_ultimo_trabajo"]
        r = self.client.get(f"/api/trabajos/{id_trabajo}/resultado", headers=self.cab,
                            name="/api/trabajos/[id]/resultado")
        if r.status_code == 200:
            self.cortes(id_trabajo, r.json()["cortes"])
