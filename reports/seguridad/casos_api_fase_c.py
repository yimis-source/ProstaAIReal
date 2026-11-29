"""Casos de seguridad de la fase C (Juan, tarea C2) contra la demostración levantada (CP-SEG-01 a 07, 10, 12 y P6).

Uso (con el entorno del backend; la demo levantada con scripts/arrancar_demo.sh):
    python reports/seguridad/casos_api_fase_c.py <url> <PROSTA_DEMO_DATOS> <PROSTA_SECRET_KEY> <carpeta de los .zip de
        generar_zips_dicom_prueba.py> <imagen.nii.gz> <referencia.nii.gz> <registro del servidor> <salida.json>
La clave hace falta para firmar el token vencido de CP-SEG-02.
Solo datos públicos (Task05) y sintéticos. Uso académico, no diagnóstico.
"""
import io
import json
import os
import secrets
import sqlite3
import statistics
import sys
import time
import zipfile
from datetime import datetime, timedelta, timezone

import httpx
import jwt

URL, DATOS, CLAVE, ZIPS, IMAGEN, REFERENCIA, REGISTRO, SALIDA = sys.argv[1:9]
c = httpx.Client(base_url=URL, timeout=120)
res = {}


def anota(caso, ok, detalle):
    res.setdefault(caso, []).append({"ok": bool(ok), "detalle": detalle})
    print(("OK   " if ok else "FALLA"), caso, detalle)


def cuenta(alias, clave):
    r = c.post("/api/acceso", json={"alias": alias, "contrasena": clave, "confirmacion": clave})
    assert r.status_code == 200, r.text
    return {"Authorization": "Bearer " + r.json()["token"]}


sufijo = secrets.token_hex(3)
A, B = f"qa_c_a{sufijo}", f"qa_c_b{sufijo}"
CLAVE_A = "Prueba-fase-C-1"
ha = cuenta(A, CLAVE_A)
hb = cuenta(B, "Prueba-fase-C-2")

# Estudio y trabajo de A, con el modelo real
with open(IMAGEN, "rb") as fi, open(REFERENCIA, "rb") as fr:
    r = c.post("/api/estudios", headers=ha,
               files=[("archivos", ("Paciente Ñandú.nii.gz", fi, "application/gzip")),
                      ("referencia", ("ref_original.nii.gz", fr, "application/gzip"))])
assert r.status_code == 201, r.text
est = r.json()
id_est = est.get("id_estudio") or est.get("id")
r = c.post(f"/api/estudios/{id_est}/procesar", headers=ha)
assert r.status_code == 201, r.text
id_trab = r.json().get("id_trabajo") or r.json().get("id")
for _ in range(240):
    e = c.get(f"/api/trabajos/{id_trab}", headers=ha).json()
    if e.get("estado") in ("completado", "fallido"):
        break
    time.sleep(1)
anota("preparacion", e.get("estado") == "completado", f"estudio {id_est}, trabajo {id_trab}: {e.get('estado')}")

rutas = [("GET", "/api/estudios"), ("POST", "/api/estudios"), ("GET", f"/api/estudios/{id_est}"),
         ("DELETE", f"/api/estudios/{id_est}"), ("POST", f"/api/estudios/{id_est}/procesar"),
         ("GET", f"/api/trabajos/{id_trab}"), ("GET", f"/api/trabajos/{id_trab}/resultado"),
         ("GET", f"/api/trabajos/{id_trab}/corte/10"), ("GET", f"/api/trabajos/{id_trab}/malla"),
         ("GET", f"/api/trabajos/{id_trab}/exportar"), ("POST", "/api/asistente")]

# CP-SEG-01 · rutas protegidas sin token
cod = {f"{m} {p}": c.request(m, p).status_code for m, p in rutas}
anota("CP-SEG-01", all(v == 401 for v in cod.values()), cod)

# CP-SEG-02 · token alterado, alg=none, firmado con otra clave y vencido
tok = ha["Authorization"].split()[1]
cab, carga, firma = tok.split(".")
alterado = f"{cab}.{carga}.{firma[:-4]}AAAA"
datos = jwt.decode(tok, options={"verify_signature": False})
ninguno = jwt.encode(datos, None, algorithm="none") if hasattr(jwt, "encode") else ""
otra = jwt.encode(datos, "otra-clave-que-no-es-la-del-servidor-1234", algorithm="HS256")
ahora = datetime.now(timezone.utc)
vencido = jwt.encode({**datos, "iat": ahora - timedelta(hours=9), "exp": ahora - timedelta(hours=1)}, CLAVE, algorithm="HS256")
valido_8h = jwt.encode({**datos, "iat": ahora, "exp": ahora + timedelta(hours=8)}, CLAVE, algorithm="HS256")
cod = {n: c.get("/api/estudios", headers={"Authorization": "Bearer " + t}).status_code
       for n, t in [("alterado", alterado), ("alg_none", ninguno), ("otra_clave", otra), ("vencido", vencido)]}
control = c.get("/api/estudios", headers={"Authorization": "Bearer " + valido_8h}).status_code
anota("CP-SEG-02", all(v == 401 for v in cod.values()) and control == 200, {**cod, "control_valido": control})

# CP-SEG-03 · datos de otro usuario
cod = {"detalle_ajeno": c.get(f"/api/estudios/{id_est}", headers=hb).status_code,
       "trabajo_ajeno": c.get(f"/api/trabajos/{id_trab}", headers=hb).status_code,
       "resultado_ajeno": c.get(f"/api/trabajos/{id_trab}/resultado", headers=hb).status_code,
       "corte_ajeno": c.get(f"/api/trabajos/{id_trab}/corte/10", headers=hb).status_code,
       "procesar_ajeno": c.post(f"/api/estudios/{id_est}/procesar", headers=hb).status_code,
       "inexistente": c.get("/api/estudios/999999", headers=hb).status_code}
lista_b = c.get("/api/estudios", headers=hb).json()
anota("CP-SEG-03", all(v == 404 for v in cod.values()) and len(lista_b if isinstance(lista_b, list) else lista_b.get("estudios", [])) == 0,
      {**cod, "historial_de_b": lista_b})

# CP-SEG-04 · contraseñas
db = sqlite3.connect(os.path.join(DATOS, "prosta_demo.db"))
tablas = [t for (t,) in db.execute("select name from sqlite_master where type='table'")]
cols = [r[1] for r in db.execute("pragma table_info(usuario)")]
filas = db.execute("select * from usuario").fetchall()
hashes = [v for f in filas for v in f if isinstance(v, str) and v.startswith("$2")]
anota("CP-SEG-04", len(hashes) == len(filas) and all(h.startswith("$2b$12$") for h in hashes)
      and not any(CLAVE_A in str(f) for f in filas), {"columnas_usuario": cols, "usuarios": len(filas), "prefijos": sorted({h[:7] for h in hashes})})

# CP-SEG-05 · errores sin información interna
pruebas = {"json_mal": c.post("/api/acceso", content=b"{no es json", headers={"content-type": "application/json"}),
           "corte_fuera": c.get(f"/api/trabajos/{id_trab}/corte/99999", headers=ha),
           "id_texto": c.get("/api/estudios/abc", headers=ha),
           "inexistente": c.get("/api/no-existe")}
texto = " ".join(r.text for r in pruebas.values())
fuga = [p for p in ("Traceback", "File \"", "sqlalchemy", "/home/", "site-packages", "psycopg", "sqlite3") if p in texto]
anota("CP-SEG-05", not fuga, {k: [v.status_code, v.text[:120]] for k, v in pruebas.items()} | {"fuga": fuga})

# CP-SEG-06 · nombres maliciosos y zip slip
nombres = ["../../x.nii.gz", "..\\..\\..\\win.nii.gz", "Paciente Ñandú'; DROP TABLE estudios;--<script>$(id)%2e%2e%2f.nii.gz"]
creados = []
for n in nombres:
    with open(IMAGEN, "rb") as fi:
        r = c.post("/api/estudios", headers=ha, files=[("archivos", (n, fi, "application/gzip"))])
    creados.append(r.status_code)
    if r.status_code == 201:
        pass
zips = {}
for z in ("zip_slip_relativa.zip", "zip_slip_absoluta.zip", "zip_slip_mixta.zip", "serie_valida.zip"):
    with open(os.path.join(ZIPS, z), "rb") as fz:
        nombre = "../../serie_valida.zip" if z == "serie_valida.zip" else z
        r = c.post("/api/estudios", headers=ha, files=[("archivos", (nombre, fz, "application/zip"))])
    zips[z] = [r.status_code, r.json().get("detalle", r.json().get("formato", ""))]
fuera = [p for p in ("/tmp/prosta_zipslip", "/tmp/prosta_zipslip_abs", "/tmp/fuera.dcm") if os.path.exists(p)]
alm = os.path.join(DATOS, "almacenamiento")
archivos = sorted(os.path.relpath(os.path.join(d, f), alm) for d, _, fs in os.walk(alm) for f in fs)
raros = [a for a in archivos if not a.startswith("estudios/EST-") or os.path.basename(a) not in
         ("imagen.nii.gz", "referencia.nii.gz") and "/trabajos/" not in a and "/resultado" not in a]
anota("CP-SEG-06", creados == [201, 201, 201] and all(zips[z][0] == 422 for z in zips if z != "serie_valida.zip")
      and zips["serie_valida.zip"][0] == 201 and not fuera,
      {"nombres": creados, "zips": zips, "fuera_de_la_carpeta": fuera, "archivos_guardados": len(archivos), "rutas_no_esperadas": raros[:10]})

# CP-SEG-07 · CORS
pre = c.options("/api/estudios", headers={"Origin": "https://evil.example", "Access-Control-Request-Method": "GET"})
get = c.get("/api/salud", headers={"Origin": "https://evil.example"})
anota("CP-SEG-07", "access-control-allow-origin" not in pre.headers and "access-control-allow-origin" not in get.headers,
      {"preflight": pre.status_code, "acao_preflight": pre.headers.get("access-control-allow-origin"), "acao_get": get.headers.get("access-control-allow-origin")})

# CP-SEG-10 · 20 ingresos fallidos
tiempos, codigos = [], []
for i in range(20):
    t0 = time.perf_counter()
    r = c.post("/api/acceso", json={"alias": A, "contrasena": f"errada-{i}-x"})
    tiempos.append(time.perf_counter() - t0)
    codigos.append(r.status_code)
ok21 = c.post("/api/acceso", json={"alias": A, "contrasena": CLAVE_A}).status_code
bloqueo = any(x in (423, 429) for x in codigos) or tiempos[-1] > 3 * tiempos[0]
anota("CP-SEG-10", bloqueo, {"codigos": sorted(set(codigos)), "media_s": round(statistics.mean(tiempos), 3),
                             "min_s": round(min(tiempos), 3), "max_s": round(max(tiempos), 3), "intento_21_correcto": ok21})

# CP-SEG-12 · aislamiento en lo nuevo
cod = {"asistente_trabajo_ajeno": c.post("/api/asistente", headers=hb, json={"pregunta": "¿Qué es el Dice?", "id_trabajo": id_trab}).status_code,
       "exportar_ajeno": c.get(f"/api/trabajos/{id_trab}/exportar", headers=hb).status_code,
       "malla_ajena": c.get(f"/api/trabajos/{id_trab}/malla", headers=hb).status_code,
       "eliminar_ajeno": c.delete(f"/api/estudios/{id_est}", headers=hb).status_code,
       "exportar_inexistente": c.get("/api/trabajos/999999/exportar", headers=hb).status_code}
sigue = c.get(f"/api/estudios/{id_est}", headers=ha).status_code
anota("CP-SEG-12", all(v == 404 for v in cod.values()) and sigue == 200, {**cod, "estudio_de_a_sigue": sigue})

# P6 · datos personales en base, almacenamiento, registro y .zip exportado
exp = c.get(f"/api/trabajos/{id_trab}/exportar", headers=ha)
zf = zipfile.ZipFile(io.BytesIO(exp.content))
contenido_zip = b"".join(zf.read(n) for n in zf.namelist())
buscar = ["Ñandú", "Paciente", "ref_original", "DROP", "<script>", "win.nii", "SINTETICO", "QA-0000", "serie_valida", "zip_slip"]
volcado = "\n".join(str(f) for t in tablas for f in db.execute(f'select * from "{t}"'))
alias_en_zip = A.encode() in contenido_zip
en_base = [b for b in buscar if b in volcado]
en_registro = [b for b in buscar if b in open(REGISTRO, encoding="utf-8", errors="replace").read()]
en_disco = []
import gzip
for a in archivos:
    raw = open(os.path.join(alm, a), "rb").read()
    if a.endswith(".gz"):
        try:
            raw = gzip.decompress(raw)
        except OSError:
            pass
    en_disco += [f"{a}:{b}" for b in buscar if b.encode() in raw]
en_zip = [b for b in buscar if b.encode() in contenido_zip]
anota("P6", not (en_base or en_registro or en_disco or en_zip or alias_en_zip),
      {"zip": zf.namelist(), "en_base": en_base, "en_registro": en_registro, "en_disco": en_disco[:10],
       "en_zip": en_zip, "alias_en_zip": alias_en_zip, "tablas": tablas})

json.dump(res, open(SALIDA, "w"), ensure_ascii=False, indent=1, default=str)
