"""CP-EST-02 (fase C): 10 subidas simultáneas de un archivo de 60 MB y 10 de un estudio que se descomprime a más de 150 MB,
con un sondeo de GET /api/estudios cada 0,25 s. Archivos sintéticos (ruido o ceros), sin datos de personas.

Uso: python tests/carga/estres_subidas.py <url> <carpeta_temporal> <carpeta_almacenamiento> <pid_uvicorn> <salida.json>
"""
import json
import os
import statistics
import sys
import threading
import time
from concurrent.futures import ThreadPoolExecutor

import httpx
import nibabel as nib
import numpy as np

URL, TMP, ALM, PID, SALIDA = sys.argv[1], sys.argv[2], sys.argv[3], int(sys.argv[4]), sys.argv[5]
CLAVE = os.environ.get("PROSTA_CARGA_CONTRASENA_EST02", "Estres-fase-C-2")
os.makedirs(TMP, exist_ok=True)
grande = os.path.join(TMP, "imagen.nii")
bomba = os.path.join(TMP, "imagen.nii.gz")
nib.save(nib.Nifti1Image((np.random.default_rng(1).random((256, 256, 240)) * 1000).astype(np.float32), np.eye(4)), grande)
nib.save(nib.Nifti1Image(np.zeros((640, 640, 140), np.float32), np.eye(4)), bomba)
tam = {"grande_mb": round(os.path.getsize(grande) / 2**20, 1), "bomba_gz_mb": round(os.path.getsize(bomba) / 2**20, 2),
       "bomba_descomprimida_mb": round(640 * 640 * 140 * 4 / 2**20)}

c = httpx.Client(base_url=URL, timeout=120)
r = c.post("/api/acceso", json={"alias": "qa_c_est02", "contrasena": CLAVE, "confirmacion": CLAVE})
h = {"Authorization": "Bearer " + r.json()["token"]}


def rss():
    for linea in open(f"/proc/{PID}/status"):
        if linea.startswith("VmRSS"):
            return round(int(linea.split()[1]) / 1024)


def inventario():
    n, b = 0, 0
    for d, _, fs in os.walk(ALM):
        for f in fs:
            n += 1
            b += os.path.getsize(os.path.join(d, f))
    return n, round(b / 2**20)


def subir(ruta):
    with open(ruta, "rb") as f:
        r = httpx.post(URL + "/api/estudios", headers=h, files=[("archivos", (os.path.basename(ruta), f))], timeout=300)
    return r.status_code, r.json().get("detalle", "")


resultado = {"tamanos": tam, "rss_antes_mb": rss(), "inventario_antes": inventario(),
             "tmp_antes": len(os.listdir("/tmp"))}
for nombre, ruta in (("60MB", grande), ("descomprime_219MB", bomba)):
    sondeo, parar = [], threading.Event()

    def sondear():
        while not parar.is_set():
            t0 = time.perf_counter()
            try:
                codigo = c.get("/api/estudios", headers=h).status_code
            except httpx.HTTPError:
                codigo = -1
            sondeo.append((codigo, (time.perf_counter() - t0) * 1000))
            time.sleep(0.25)

    hilo = threading.Thread(target=sondear)
    hilo.start()
    t0 = time.perf_counter()
    with ThreadPoolExecutor(10) as ex:
        resp = list(ex.map(subir, [ruta] * 10))
    dur = time.perf_counter() - t0
    time.sleep(1)
    parar.set()
    hilo.join()
    ms = sorted(x[1] for x in sondeo)
    resultado[nombre] = {"respuestas": sorted({f"{a} {b}" for a, b in resp}), "n": len(resp), "segundos": round(dur, 2),
                         "sondeo": {"n": len(sondeo), "ok": sum(1 for x in sondeo if x[0] == 200),
                                    "p50_ms": round(statistics.median(ms), 1), "p95_ms": round(ms[int(0.95 * (len(ms) - 1))], 1),
                                    "max_ms": round(max(ms), 1)},
                         "rss_despues_mb": rss()}
historial = c.get("/api/estudios", headers=h).json()
resultado.update({"inventario_despues": inventario(), "tmp_despues": len(os.listdir("/tmp")),
                  "historial_cuenta": len(historial), "salud": c.get("/api/salud").json()})
time.sleep(60)
resultado["rss_1min_despues_mb"] = rss()
for ruta in (grande, bomba):
    os.remove(ruta)
json.dump(resultado, open(SALIDA, "w"), ensure_ascii=False, indent=1)
print(json.dumps(resultado, ensure_ascii=False))
