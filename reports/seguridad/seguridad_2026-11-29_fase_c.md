# Informe de pruebas de seguridad · fase C del Plan de Pruebas v1.2 (tarea C2)

Prosta-AI es un prototipo académico de segmentación de próstata en MRI. No es una herramienta de diagnóstico.

| Campo | Valor |
|---|---|
| Fecha | 29/11/2026, de 11:46 a 12:00 aprox. (hora de Colombia) |
| Responsable | Juan David Riascos Erazo (Analista, Gerente de calidad), con Fernando en la revisión de datos personales |
| Versión probada | `v0.7-ciclo7` (`2e7c6b9`), el mismo código de `c51cfc6`. La fase B se hizo sobre `e93c02b`, antes de las correcciones de la 1818; esta fase repite **todos** los casos sobre la versión final, como pedía C2 |
| Equipo y SO | AMD Ryzen 5 5600G (12 hilos), 30,7 GB de RAM, Arch Linux (núcleo 7.3.6), Python 3.12.14, Node 24.21.0 |
| Despliegue probado | Modo demo: `scripts/arrancar_demo.sh` con SQLite, API e interfaz en el mismo puerto (`localhost:7860`), `PROSTA_SECRET_KEY` aleatoria de 54 caracteres, pesos reales del modelo y asistente por reglas |
| Datos | Task05_Prostate (MSD, público), leído en su sitio. Series DICOM sintéticas de `generar_zips_dicom_prueba.py`. Cuentas de prueba con alias aleatorio (`qa_c_a…`, `qa_c_b…`). Sin datos de personas |
| Herramientas | pip-audit 2.10.1 (`uvx`, entorno aparte), npm audit (npm 12.2.1), OWASP ZAP 2.17.0 con JRE 21.0.13 portátil, curl, y `casos_api_fase_c.py` (httpx y PyJWT del entorno del backend) para los casos de la API |

## Resumen

| Caso | Descripción | Fase B | Fase C |
|---|---|---|---|
| CP-SEG-01 | Rutas protegidas sin token | Pasa | **Pasa** (11 de 11 con 401) |
| CP-SEG-02 | Token alterado o vencido | Fase A | **Pasa** (4 de 4 con 401; el control válido, 200) |
| CP-SEG-03 | Datos de otro usuario | Fase A | **Pasa** (5 de 5 con 404; historial vacío) |
| CP-SEG-04 | Contraseñas | Fase A | **Pasa** (solo hash bcrypt `$2b$12$`) |
| CP-SEG-05 | Errores sin información interna | Fase A | **Pasa** |
| CP-SEG-06 | Nombres maliciosos y zip slip | Pasa | **Pasa** (con D-055 en el generador) |
| CP-SEG-07 | CORS | Fase A | **Pasa** |
| CP-SEG-08 | ZAP y cabeceras | Pasa con observaciones | **Pasa con observaciones**, sin cambios (RT-18) |
| CP-SEG-09 | Dependencias | Pasa con observaciones | **Pasa con observaciones**, sin avisos nuevos (RT-15) |
| CP-SEG-10 | 20 ingresos fallidos | No pasa | **No pasa**, igual (RT-14, aceptado en RD-37) |
| CP-SEG-11 | Clave propia en la demo | Pasa | **Pasa** |
| CP-SEG-12 | Aislamiento en lo nuevo | Pasa | **Pasa** (5 de 5 con 404) |
| P6 | Ningún dato personal en base, disco, registro ni `.zip` exportado | Con observación | **Sin observaciones** (0 coincidencias) |

Los casos de la API se corrieron con `casos_api_fase_c.py`, que deja el detalle en `casos_api_2026-11-29_fase_c.json`.

## Resultado por caso

### CP-SEG-01 · Rutas protegidas sin token
Las 11 rutas de estudios, trabajos y asistente (`GET` y `POST /api/estudios`, detalle, `DELETE`, procesar, estado,
resultado, corte, malla, exportar y `POST /api/asistente`) respondieron **401** sin token.

### CP-SEG-02 · Token alterado, `alg=none`, con otra clave y vencido
Cuatro tokens: firma cambiada, `alg=none` sin firma, firmado con otra clave y uno con `exp` de hace una hora firmado
con la clave de la demo. Los cuatro dan **401**. El control, un token de 8 h con la clave correcta, da 200.

### CP-SEG-03 · Datos de otro usuario
Con la cuenta B sobre el estudio y el trabajo de A: detalle, trabajo, resultado, corte y procesar dan **404**, igual
que un id inexistente. El historial de B sale vacío.

### CP-SEG-04 · Contraseñas
La tabla `usuario` tiene `id_usuario`, `alias`, `hash_contrasena` y `fecha_creacion`. Los dos hashes empiezan por
`$2b$12$` (bcrypt, costo 12) y la contraseña no aparece en ninguna columna.

### CP-SEG-05 · Errores sin información interna
JSON mal formado: 422 «Datos no válidos.». Corte fuera de rango: 422 «El corte debe estar entre 0 y 19.». Id de
texto: 422 con el nombre del campo y sin su valor. Ruta inexistente: 404 «Recurso no encontrado.». Ninguna respuesta
tiene `Traceback`, rutas del servidor, `sqlalchemy`, `sqlite3` ni `site-packages`. El 500 genérico con la base caída
se vio en CP-EST-03 (`reports/rendimiento/carga_estres_2026-11-29_fase_c.md`).

### CP-SEG-06 · Nombres maliciosos y zip slip

| Archivo subido (nombre que mandó el cliente) | Respuesta |
|---|---|
| `../../x.nii.gz` | 201, guardado como `estudios/EST-NNNN/imagen.nii.gz` |
| `..\..\..\win.nii.gz` | 201, el mismo patrón |
| `Paciente Ñandú'; DROP TABLE estudios;--<script>$(id)%2e%2e%2f.nii.gz` | 201, el mismo patrón |
| `.zip` DICOM con miembros `../../../../tmp/prosta_zipslip/c000.dcm` … | 422 «El archivo .zip contiene rutas no permitidas.» |
| `.zip` con 15 miembros válidos y uno `../fuera.dcm` | 422, el mismo mensaje |
| `.zip` DICOM válido subido como `../../serie_valida.zip` | 201, formato DICOM |
| `.zip` con miembros **absolutos** `/tmp/prosta_zipslip_abs/c000.dcm` … (armado con `ZipInfo`) | 422, el mismo mensaje |

No apareció ningún archivo fuera de `almacenamiento/estudios/EST-NNNN/`, tampoco en `/tmp/prosta_zipslip*`.

**Defecto D-055 (en el generador de pruebas, no en la aplicación).** El `zip_slip_absoluta.zip` que arma
`generar_zips_dicom_prueba.py` no tenía rutas absolutas: `ZipFile.write` de Python quita la `/` inicial y los
miembros quedaban como `tmp/prosta_zipslip_abs/c000.dcm`. Por eso, en la primera corrida, ese `.zip` se aceptó (201)
y se guardó bien dentro de su carpeta, que es lo correcto para rutas relativas sin `..`. Con un `.zip` armado con
`ZipInfo` y la ruta `/tmp/…` de verdad, la API lo rechaza con 422 y no escribe nada. Las pruebas unitarias ya
cubrían las rutas absolutas (`backend/tests/pipeline/test_pipeline_dicom.py`, con `/etc/fuera.dcm` y `C:/fuera.dcm`).
La fila de la fase B sobre miembros absolutos no se puede reproducir con el generador que estaba en el repositorio;
la protección queda verificada ahora. El generador se corrigió para que use `ZipInfo` (`fix(seguridad)`).

### CP-SEG-07 · CORS
Un preflight desde `https://evil.example` responde 400 sin `access-control-allow-origin`, y un `GET` con ese origen
no recibe la cabecera.

### CP-SEG-08 · OWASP ZAP y cabeceras
Mismo plan de automatización de la fase B (`zap_plan_baseline.yaml`, con el puerto 7860): `openapi.json` (15 URL),
araña (28 URL) y escaneo pasivo, sin sesión. Informes: `zap_baseline_2026-11-29_fase_c.md` y `.json`.

| Alerta de ZAP | Riesgo | Instancias | Igual que en la fase B |
|---|---|---:|---|
| Content Security Policy (CSP) Header Not Set | Medio | 2 | Sí (D-049) |
| Missing Anti-clickjacking Header | Medio | 2 | Sí (D-049) |
| X-Content-Type-Options Header Missing | Bajo | 5 | Sí (D-049) |
| Information Disclosure - Suspicious Comments | Informativo | 1 | Sí (falso positivo en el código minificado) |
| Modern Web Application | Informativo | 2 | Sí |

Revisión con curl (`revision_cabeceras_curl_2026-11-29_fase_c.txt`): siguen sin `Content-Security-Policy`,
`X-Frame-Options`, `X-Content-Type-Options` ni `Referrer-Policy`; `server: uvicorn` sin versión; `PUT`, `PATCH`,
`DELETE` y `TRACE` sobre `/api/salud` dan 404 (D-051) y `TRACE /` y `POST /` dan 405; `/docs`, `/redoc` y
`/openapi.json` responden 200 (D-050); `/.env` y `/../../etc/passwd` devuelven el `index.html` de la interfaz. **0
alertas altas.** Todo sigue en RT-18.

### CP-SEG-09 · Dependencias
**Backend.** `uv export --frozen --all-extras` de `backend/uv.lock` (55 paquetes, con el extra `dev`) y
`pip-audit --no-deps`. La línea de torch `2.5.1+cpu` se pasa como `torch==2.5.1`, porque pip-audit consulta PyPI y la
variante `+cpu` no está ahí; sin ese cambio, pip-audit audita otra versión de torch. Resultado: **158 avisos en 7
paquetes, los mismos de la fase B: 0 nuevos y 0 desaparecidos** (starlette 0.41.3: 14; monai 1.4.0: 13; pillow
11.1.0: 72; pyjwt 2.10.1: 22; pytest 8.3.4: 2; python-multipart 0.0.20: 12; torch 2.5.1: 23). Las decisiones de la
fase B siguen valiendo (RT-15 para starlette y python-multipart; los demás no se alcanzan desde la API).

**Frontend.** `npm audit`: 4 avisos (vite alto, solo desarrollo; esbuild, react-router y react-router-dom moderados).
Con `--omit=dev`: 2 moderados y ningún alto. Iguales a la fase B.

### CP-SEG-10 · 20 ingresos fallidos seguidos
Los 20 dieron 401, con una media de 0,197 s (de 0,197 a 0,199 s), sin bloqueo, sin 429 y sin un retardo que crezca. El
intento 21, con la contraseña correcta, dio 200. **No pasa**, igual que en la fase B. Sigue aceptado en RT-14 (RD-37).

### CP-SEG-11 · Clave propia en la demo
`arrancar_demo.sh` no arranca sin `PROSTA_SECRET_KEY` ni con la clave de desarrollo («Falta PROSTA_SECRET_KEY … no
se arranca.») ni con una de 22 caracteres («PROSTA_SECRET_KEY debe tener al menos 32 caracteres.»).

### CP-SEG-12 · Aislamiento en lo nuevo
Con la cuenta B sobre el trabajo de A: asistente con `id_trabajo`, exportar, malla y eliminar dan **404**; exportar un
trabajo inexistente, 404. El estudio de A sigue (200).

### P6 · Datos personales
Se buscaron «Ñandú», «Paciente», «ref_original», «DROP», «<script>», «win.nii», las etiquetas sintéticas «SINTETICO» y
«QA-0000», «serie_valida», «zip_slip» y el alias de la cuenta en: las 8 tablas de la base, los 10 archivos del
almacenamiento (descomprimidos), el registro del servidor y el `.zip` exportado (`mascara_roi.nii.gz`,
`imagen_roi.png`, `resultado.json`). **0 coincidencias.** El nombre original que mandó el cliente no queda en ningún
lado y el `.zip` no lleva el alias.

## Defectos

| Id | Severidad | Descripción | Estado |
|---|---|---|---|
| D-055 | Baja | El generador de `.zip` de prueba no creaba rutas absolutas (ver CP-SEG-06) | Corregido en el generador |

Los demás hallazgos son los de la fase B y siguen aceptados (D-047 a D-052, RT-14, RT-15 y RT-18).

## Conclusión

Sobre la versión final, los 12 casos de seguridad dan el mismo resultado que en la fase B o mejor. P6 queda sin
observaciones. No aparece ninguna alerta alta ni ningún aviso nuevo de dependencias. CP-SEG-10 sigue sin pasar y
sigue aceptado como riesgo residual.
