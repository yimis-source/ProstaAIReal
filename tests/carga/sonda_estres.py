"""Sonda de CP-EST-03 (fase C): cada segundo pide GET /api/estudios (con sesión) y GET /api/salud y anota código, tiempo y
cuerpo corto. Uso: python tests/carga/sonda_estres.py <url> <segundos> <salida.csv>"""
import csv
import sys
import time

import httpx

URL, SEG, SALIDA = sys.argv[1], int(sys.argv[2]), sys.argv[3]
c = httpx.Client(base_url=URL, timeout=10)
r = c.post("/api/acceso", json={"alias": "qa_c_sonda", "contrasena": "Sonda-fase-C-3", "confirmacion": "Sonda-fase-C-3"})
h = {"Authorization": "Bearer " + r.json()["token"]}
with open(SALIDA, "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["hora", "ruta", "codigo", "ms", "cuerpo"])
    fin = time.time() + SEG
    while time.time() < fin:
        for ruta, cab in (("/api/estudios", h), ("/api/salud", {})):
            t0 = time.perf_counter()
            try:
                r = c.get(ruta, headers=cab)
                cod, cuerpo = r.status_code, r.text[:90]
            except httpx.HTTPError as e:
                cod, cuerpo = -1, type(e).__name__
                c = httpx.Client(base_url=URL, timeout=10)
            w.writerow([time.strftime("%H:%M:%S"), ruta, cod, round((time.perf_counter() - t0) * 1000, 1), cuerpo])
        f.flush()
        time.sleep(1)
