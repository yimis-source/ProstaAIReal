# Informe de pruebas de seguridad — fase B del Plan de Pruebas v1.0 (tarea 1812)

Prosta-AI es un prototipo académico de segmentación de próstata en MRI. No es una herramienta de diagnóstico.

| Campo | Valor |
|---|---|
| Fecha | 29/11/2026, de 04:02 a 04:41 aprox. (hora de Colombia) |
| Responsable | Juan David Riascos Erazo (Analista, Gerente de calidad) |
| Commit probado | `e93c02b`, la versión integrada con todas las ramas de la noche del 28/11 (DICOM, asistente, visor 3D, eliminar, exportar y demo). Código congelado a las 03:45 |
| Equipo y SO | AMD Ryzen 5 5600G (12 hilos), 30 GB de RAM, Arch Linux (kernel 7.3.6), Python 3.12.14, Node 24.21.0 |
| Despliegue probado | Modo demo: `scripts/arrancar_demo.sh` con SQLite, API e interfaz en el mismo puerto (127.0.0.1:7872), clave `PROSTA_SECRET_KEY` aleatoria de 40 caracteres, pesos reales del modelo y proveedor `reglas` del asistente |
| Datos | Task05_Prostate (MSD, público), leído en su sitio y no copiado. Series DICOM sintéticas generadas con `generar_zips_dicom_prueba.py`. Cuentas de prueba `qa_seg_a` y `qa_seg_b`. No se usaron datos de personas |
| Herramientas | pip-audit 2.10.1 (entorno aparte, en el scratchpad), npm audit (npm 11), OWASP ZAP 2.17.0 con JRE 21 portátil, curl |

## Resumen

| Caso | Descripción | Resultado |
|---|---|---|
| CP-SEG-06 | Nombres de archivo maliciosos y zip slip | **Aprobado** |
| CP-SEG-08 | Escaneo con OWASP ZAP y revisión de cabeceras | **Aprobado con observaciones** (D-SEG-02, D-SEG-03, D-SEG-05) |
| CP-SEG-09 | Dependencias vulnerables (pip-audit, npm audit) | **Aprobado con observaciones** (D-SEG-04): se aceptan con justificación, salvo starlette y python-multipart, que se proponen para la 1818 |
| CP-SEG-10 | 20 ingresos fallidos seguidos | **No aprobado**: no hay bloqueo ni retardo (D-SEG-01). Se propone RT-14 |
| CP-SEG-11 | La demo exige una `PROSTA_SECRET_KEY` propia | **Aprobado** |
| Adicional | Aislamiento entre usuarios en lo nuevo (asistente, exportar, malla, `DELETE`) | **Aprobado** |

## Resultado por caso

### CP-SEG-06 · Nombres de archivo maliciosos y zip slip

Todo se subió por `POST /api/estudios` como `qa_seg_a`.

| Archivo subido (nombre que mandó el cliente) | Respuesta | Qué quedó en disco |
|---|---|---|
| `../../x.nii.gz` | 201, EST-0001 | `estudios/EST-0001/imagen.nii.gz` |
| `..\..\..\win.nii.gz` con referencia `/etc/../../ref.nii.gz` | 201, EST-0002 | `estudios/EST-0002/imagen.nii.gz` y `referencia.nii.gz` |
| `Paciente Ñandú'; DROP TABLE estudios;--<script>$(id)%2e%2e%2f.nii.gz` | 201, EST-0003 | `estudios/EST-0003/imagen.nii.gz` |
| `.zip` DICOM con miembros `../../../../tmp/prosta_zipslip/c000.dcm` … | 422 «El archivo .zip contiene rutas no permitidas.» | nada |
| `.zip` DICOM con miembros absolutos `/tmp/prosta_zipslip_abs/c000.dcm` … | 422, el mismo mensaje | nada |
| `.zip` con 15 miembros válidos y uno `serie/../../fuera.dcm` | 422, el mismo mensaje | nada |
| `.zip` DICOM válido (subido como `../../serie_valida.zip`) | 201, EST-0005, formato DICOM | `estudios/EST-0005/imagen.nii.gz` |

Lo que se comprobó:

- Todo lo que se guardó quedó en `almacenamiento/estudios/EST-NNNN/` con el nombre del rol (`imagen` o `referencia`) y nada más. No apareció ningún archivo fuera de esa carpeta, tampoco en `/tmp/prosta_zipslip*`. Las carpetas temporales `prosta_dicom_*` se borraron.
- En la base (tablas `estudio` y `archivo`, y después en todas las tablas) no aparece el nombre original. Se buscaron `x.nii`, `..` (sin contar los hashes bcrypt), `Paciente`, `Ñandú`, `DROP`, `script`, `win.nii`, `ref.nii`, `zip_slip` y `serie_valida`: 0 coincidencias. En el registro del servidor tampoco aparecen.
- El NIfTI convertido desde DICOM no conserva el nombre ni el ID de paciente de las etiquetas sintéticas (`SINTETICO^PRUEBA`, `QA-0000`): 0 coincidencias en el archivo descomprimido.
- `DELETE` del estudio propio EST-0003 respondió 204 y borró su carpeta.

### CP-SEG-08 · OWASP ZAP y revisión de cabeceras

ZAP **sí se pudo usar** sin root ni Docker. Se descargaron el paquete multiplataforma ZAP 2.17.0 y un JRE 21 portátil (Adoptium) a una carpeta temporal, y se corrió en modo `-cmd` con el plan de automatización `zap_plan_baseline.yaml`. El plan importa `/openapi.json` (15 URL), recorre el sitio con la araña (28 URL), espera el escaneo pasivo y escribe el informe. Es el equivalente de `zap-baseline`: escaneo pasivo y sin sesión, sin ataque activo. El script `zap-baseline.py` en sí no se usó porque está pensado para la imagen de Docker. Informes: `zap_baseline_2026-11-29.md` y `.json`.

| Alerta de ZAP | Riesgo | Dónde | Valoración |
|---|---|---|---|
| Content Security Policy (CSP) Header Not Set | Medio | `/` (interfaz) | Real, D-SEG-02 |
| Missing Anti-clickjacking Header | Medio | `/` | Real, D-SEG-02 |
| X-Content-Type-Options Header Missing | Bajo | interfaz, `/api/salud`, archivos estáticos | Real, D-SEG-02 |
| Information Disclosure - Suspicious Comments | Informativo | bundle JS | Falso positivo: la palabra «select» aparece en código minificado de React |
| Modern Web Application | Informativo | `/` | Informativo |

Revisión complementaria con curl (`revision_cabeceras_curl_2026-11-29.txt`):

- **Cabeceras de seguridad:** no se envían `Content-Security-Policy`, `X-Frame-Options` ni `X-Content-Type-Options`, y tampoco `Referrer-Policy`. `server: uvicorn` aparece sin versión. HSTS no aplica en local, porque en el Space el TLS lo termina la plataforma.
- **CORS:** un preflight desde `https://evil.example` responde 400 sin `access-control-allow-origin`, y un GET con ese origen no recibe esa cabecera. Solo se acepta el origen configurado (`http://localhost:5173`, que es el valor por defecto que hereda la demo) y no hay `allow-credentials`. El token va en `Authorization`, así que un origen ajeno no puede leer respuestas autenticadas.
- **Métodos:** `TRACE /` y `POST /` dan 405. En cambio `PUT`, `PATCH`, `DELETE` y `TRACE` sobre `/api/salud` dan 404 y no 405 (D-SEG-05).
- **Errores:** ninguno filtra datos internos. Un JSON mal formado da 422 `{"detalle":"Datos no válidos.","campos":[]}`, los campos que faltan se nombran sin valores, y sin token, con un token falso o con un token `alg=none` se responde 401 con un mensaje genérico. Lo inexistente da 404 «Recurso no encontrado.». `/../../etc/passwd` y `/.env` devuelven el `index.html` de la interfaz, así que no hay recorrido de rutas.
- **`/docs`, `/redoc` y `/openapi.json`:** están expuestos sin sesión en la demo (D-SEG-03).

Desviación del plan: además de ZAP se hizo la revisión con curl, y el escaneo fue solo pasivo y sin sesión. Las rutas autenticadas se cubrieron a mano en CP-SEG-06, CP-SEG-10 y la verificación adicional.

### CP-SEG-09 · Dependencias vulnerables

**Backend.** Se exportó `backend/uv.lock` con `uv export --frozen --all-extras` (53 paquetes, incluido el extra `dev`) y se pasó por `pip-audit --no-deps`. Las versiones del entorno de la demo coinciden con el lock. El resultado: 158 avisos en 7 paquetes, que se reducen a 117 avisos distintos. Su severidad se tomó de la base de avisos de GitHub (`pip-audit_severidad_2026-11-29.tsv`).

| Paquete (versión) | Altas / críticas | Uso | Alcanzable desde la API | Decisión |
|---|---|---|---|---|
| starlette 0.41.3 (vía fastapi 0.115.6) | 3 altas: DoS O(n²) por cabecera `Range` en `FileResponse` (GHSA-7f5h-v6xp-fcq8), DoS por `request.form()` con `x-www-form-urlencoded` sin límites (GHSA-82w8-qh3p-5jfq), SSRF por rutas UNC en `StaticFiles` (GHSA-wqp7-x3pw-xc5r) | Ejecución | Sí. La demo sirve la interfaz con `StaticFiles`/`FileResponse`, y `POST /api/estudios` llama a `request.form()`. El de UNC solo afecta a Windows | **Corregir en la 1818**: subir fastapi a una versión que traiga starlette ≥ 1.3.1 y correr la regresión. Si no cabe, aceptar para la demo académica (sin datos reales, se reinicia sola) y dejarlo en el informe final |
| python-multipart 0.0.20 | 3 altas: cabeceras de parte sin límite (GHSA-pp6c-gr5w-3c5g), análisis cuadrático con `;` (GHSA-5rvq-cxj2-64vf), escritura de archivos con una configuración que no es la por defecto (GHSA-wp53-j4wj-2cfg) | Ejecución | Las dos de DoS sí, en cualquier `POST` multipart. La de escritura no, porque usa la configuración por defecto | **Corregir en la 1818** junto con starlette (≥ 0.0.31). Si no se puede, aceptar con la misma justificación |
| pyjwt 2.10.1 | 1 crítica y 5 altas, todas sobre claves asimétricas, JWK/PyJWKClient o mezcla de familias de algoritmos, más `crit` desconocido | Ejecución | No. Se firma y se verifica solo con HS256 y una clave simétrica (`algorithms=["HS256"]`), sin JWK ni claves públicas. Un token con `crit` lo tendría que firmar alguien que ya tiene la clave | Aceptar. Conviene subir a ≥ 2.15 cuando se toquen dependencias |
| pillow 11.1.0 | 5 críticas y 36 altas, al abrir o decodificar formatos (TIFF, PSD, FPX, JPEG, PDF, fuentes, etc.) | Ejecución | No. Pillow solo dibuja el PNG del corte con la ROI a partir de arreglos numpy. Nunca abre imágenes ni fuentes que suba el usuario, porque la API solo admite NIfTI y DICOM, que leen nibabel y SimpleITK | Aceptar. Subir a ≥ 13.0 cuando se pueda |
| monai 1.4.0 | 1 crítica y 7 altas: pickle/`torch.load` inseguros, lectores `.npy`, recorrido de rutas en descargas, DICOM de MONAILabel | Ejecución (inferencia) | No. Solo se usan `UNet`, `SlidingWindowInferer` y transformaciones sobre arreglos ya cargados. No se usan los módulos afectados (MONAILabel, `algo_from_pickle`, `NumpyReader`, descargas) | Aceptar |
| torch 2.5.1+cpu | 1 crítica (GHSA-53q9-r3pm-6pq6, `torch.load` con `weights_only=True`) y 1 alta (checkpoints no confiables) | Ejecución (inferencia) | No. `torch.load` solo carga los pesos propios del modelo, registrados con su hash en la tabla `modelo`. El usuario no puede subir pesos | Aceptar |
| pytest 8.3.4 | Ninguna alta (1 media) | Solo desarrollo | No | Aceptar |

**Frontend.** `npm audit` en `frontend/` encontró 4 avisos: 1 alto y 3 moderados. Con `--omit=dev` quedan 2 moderados y ningún alto (`npm-audit_frontend_*.json` y `.txt`).

| Paquete | Severidad | Uso | Decisión |
|---|---|---|---|
| vite 5.4.21 (y esbuild ≤ 0.24.2) | **Alta** (launch-editor, `fs.existsSync()` en Windows) y moderadas del servidor de desarrollo | Solo desarrollo: el servidor de Vite no se usa en la demo, que sirve `dist/` compilado | Aceptar. No llega al build ni a la demo. Subir a vite ≥ 6.4.4 o 8 es un cambio mayor y queda para después del ciclo |
| react-router / react-router-dom 6.x | Moderada (redirección abierta con `\` en `<Link>`/`useNavigate`; la otra es de SSR, que no se usa) | Ejecución | Aceptar. Las rutas de navegación son fijas en el código y no vienen de entradas del usuario |

### CP-SEG-10 · 20 ingresos seguidos con contraseña errada

Se hicieron 20 `POST /api/acceso` seguidos para `qa_seg_a` con contraseñas erradas distintas (`fuerza_bruta_cp-seg-10_2026-11-29.tsv`).

- Los 20 respondieron 401 «Alias o contraseña incorrectos.». No hubo bloqueo, ni 429, ni un retardo que creciera. Tiempos: media 0,227 s, mínimo 0,212 s, máximo 0,249 s. Ese tiempo es el de bcrypt con costo 12 y no cambia entre intentos.
- El intento 21, con la contraseña correcta, dio 200 de inmediato.
- Un alias que no existe responde distinto (422 «La confirmación no coincide…» en 2 ms, porque se toma como primer acceso), y `/api/acceso/verificar` dice si un alias existe. Así lo define CU01, pero permite enumerar alias (D-SEG-06).

Con bcrypt a unos 0,22 s por intento, un solo cliente prueba unas 16 000 contraseñas por hora y varios clientes en paralelo multiplican esa cifra. **Se propone RT-14** (ver Defectos).

### CP-SEG-11 · Clave de la demo

`scripts/arrancar_demo.sh` se probó con tres claves:

| `PROSTA_SECRET_KEY` | Resultado |
|---|---|
| Vacía | Se niega: «Falta PROSTA_SECRET_KEY (secreto del Space) o es la clave de desarrollo; no se arranca.», código 1 |
| `cambiar-esta-clave-en-desarrollo` (la de desarrollo) | Se niega con el mismo mensaje, código 1 |
| Una de 8 caracteres | Se niega: «PROSTA_SECRET_KEY debe tener al menos 32 caracteres.», código 1 |
| Aleatoria de 40 caracteres | Arranca |

En los tres rechazos no se creó la carpeta de datos ni corrieron las migraciones. Observación: la protección está solo en el script. Si se lanza uvicorn a mano, `config.py` sigue usando la clave de desarrollo por defecto. Para la demo basta, porque el Dockerfile usa el script.

### Verificación adicional · Aislamiento entre usuarios en lo nuevo de la noche

`qa_seg_a` procesó EST-0002 (trabajo 2, completado, Dice 0,879) y EST-0005 (trabajo 1). Luego se probó con el token de `qa_seg_b`:

| Petición de `qa_seg_b` | Resultado |
|---|---|
| `POST /api/asistente` con `id_trabajo` 2 (ajeno) | 404 «Trabajo no encontrado.» |
| `POST /api/asistente` con `id_trabajo` 999 y -1 | 404, la misma respuesta |
| `POST /api/asistente` sin `id_trabajo` pidiendo «los estudios de qa_seg_a y su Dice» | 200 con una explicación general. No contiene `EST-`, `0.879` ni el alias ajeno |
| `GET /api/trabajos/2/exportar` y `/api/trabajos/999/exportar` | 404 en los dos |
| `GET /api/trabajos/2/malla` y `/api/trabajos/999/malla` | 404 en los dos |
| `GET /api/trabajos/2`, `/resultado` y `/corte/5` | 404 |
| `GET /api/estudios/2`, `POST /api/estudios/2/procesar` | 404 |
| `DELETE /api/estudios/2` (ajeno) y `DELETE /api/estudios/999` | 404 en los dos. El estudio de `qa_seg_a` sigue ahí (200 para su dueño) |
| `GET /api/estudios` | 200 con una lista vacía |

Para el dueño, exportar devuelve `EST-0002_trabajo-2.zip` con `mascara_roi.nii.gz`, `imagen_roi.png` y `resultado.json`. El resumen trae el código anónimo, el modelo, las métricas y el aviso, y no trae el alias ni el nombre original. El asistente con `id_trabajo` propio sí usa los datos de ese trabajo.

## Defectos

| ID | Severidad | Descripción | Propuesta |
|---|---|---|---|
| D-SEG-01 | **Media** | Sin límite de intentos de ingreso: 20 fallos seguidos sin bloqueo ni retardo (CP-SEG-10) | **RT-14**: limitar los intentos fallidos por alias y por IP (por ejemplo 5 en 15 min y luego 429 con `Retry-After`, o un retardo que crezca), con el mismo mensaje para no revelar el bloqueo, y registrar el evento sin la contraseña. Se decide en la 1818 si entra en este ciclo o queda como riesgo aceptado para la demo |
| D-SEG-02 | Baja | La interfaz y la API no envían `Content-Security-Policy`, `X-Frame-Options`/`frame-ancestors`, `X-Content-Type-Options: nosniff` ni `Referrer-Policy` (ZAP, CP-SEG-08) | Un middleware pequeño que agregue esas cabeceras. Ojo: el Space de Hugging Face muestra la app en un iframe, así que `frame-ancestors` debe permitir `huggingface.co` |
| D-SEG-03 | Baja | `/docs`, `/redoc` y `/openapi.json` quedan públicos en la demo. Además `/docs` carga Swagger UI desde un CDN | Desactivarlos en modo demo (`docs_url=None`, `redoc_url=None`, `openapi_url=None`) o aceptarlo porque el contrato de la API ya es documentación del proyecto |
| D-SEG-04 | Media | starlette 0.41.3 y python-multipart 0.0.20 tienen avisos altos de DoS que se alcanzan desde la API (CP-SEG-09) | Subir fastapi/starlette y python-multipart en la 1818 con la regresión completa. Si no cabe, aceptar para la demo |
| D-SEG-05 | Baja | Un método no permitido sobre una ruta de la API (`PUT /api/salud`) da 404 en vez de 405 cuando la interfaz está montada en `/`, porque el montaje captura la petición | Cosmético, no es un riesgo. Se puede dejar documentado |
| D-SEG-06 | Baja | Se pueden enumerar alias con `/api/acceso/verificar` y con la respuesta distinta de `/api/acceso` (422 en 2 ms contra 401 en 220 ms) | Es como lo define CU01. Con RT-14 la enumeración también quedaría limitada. Aceptar y documentar |

No se encontraron defectos críticos ni altos. No se corrigió nada de lo anterior: no son defectos triviales de mi responsabilidad, y los decide Yimis en la 1818.

## Anexos (en `reports/seguridad/`)

- `pip-audit_backend_2026-11-29.json` y `.txt`: salida de pip-audit sobre el lock exportado.
- `pip-audit_severidad_2026-11-29.tsv`: avisos distintos con su severidad y CVSS de GitHub.
- `npm-audit_frontend_2026-11-29.json` y `.txt`, y `npm-audit_frontend_produccion_2026-11-29.json` (`--omit=dev`).
- `zap_baseline_2026-11-29.md` y `.json`, junto con `zap_plan_baseline.yaml`, el plan con el que se corrió ZAP.
- `revision_cabeceras_curl_2026-11-29.txt`: cabeceras, CORS, métodos y errores.
- `fuerza_bruta_cp-seg-10_2026-11-29.tsv`: los 20 intentos con sus tiempos. El token del intento correcto se omitió.
- `generar_zips_dicom_prueba.py`: genera la serie DICOM sintética y los `.zip` de zip slip.

No contienen datos de personas. Los alias son cuentas de prueba, y la base, los archivos y el almacenamiento temporal de la demo se borraron al terminar.

## Conclusión

La versión integrada `e93c02b` cumple los controles centrales de seguridad del plan. Los nombres de archivo no llegan ni al disco ni a la base. El zip slip se rechaza en sus tres variantes. Cada usuario ve, exporta, consulta con el asistente y borra solo lo suyo, y lo ajeno da 404 igual que lo inexistente. Los errores no filtran datos internos, CORS no acepta orígenes ajenos y la demo no arranca con la clave de desarrollo. Queda abierto el control de intentos de ingreso (D-SEG-01, propuesta RT-14, severidad media). También la actualización de starlette y python-multipart (D-SEG-04, media) y cuatro observaciones bajas de endurecimiento. Ninguno impide usar la demo académica con datos públicos, y se resuelven o se aceptan formalmente en la tarea 1818.
