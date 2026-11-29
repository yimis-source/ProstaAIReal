# Uso

Salvo que se indique otra carpeta, los comandos se ejecutan desde la raíz del repositorio con el entorno de
`backend/.venv` activado (`source backend/.venv/bin/activate`; en Windows `backend\.venv\Scripts\activate`) o
escribiendo `backend/.venv/bin/python` en lugar de `python` (ver [Instalación](instalacion.md)). Los informes
publican solo cifras; las imágenes van a `salidas/` (fuera de git). Uso académico, no diagnóstico.

## Preparación de datos

```bash
python scripts/inventario_datos.py           # reports/datos/inventario_datos.md y .csv
python scripts/verificar_anonimizacion.py    # reports/datos/verificacion_anonimizacion.md
python scripts/analizar_geometria.py         # reports/datos/geometria.md y CSV por conjunto
python scripts/control_calidad.py            # reports/calidad/control_calidad.md y .csv
python scripts/convertir_nifti.py            # datos/convertidos/ + reports/calidad/conversion_nifti.md
python scripts/verificar_fuga.py             # reports/division/verificacion_division.md
python scripts/preprocesar.py ENTRADA SALIDA [--espaciado 0.5] [--sin-normalizar]
```

Resultados registrados: control de calidad con 32/32 casos MSD con máscara, 16/16 sin máscara, 50/50 y 30/30 de
PROMISE12 aprobados (0 excluidos). División 22/5/5 sin intersecciones; 12 casos de MSD son el mismo estudio que
uno de PROMISE12 (2 de ellos en prueba), por lo que PROMISE12 no se usa para entrenar ni evaluar.

## ROI de un caso

```bash
python scripts/generar_roi.py --caso prostate_13
python scripts/generar_roi.py --imagen ruta/estudio.nii.gz [--referencia ruta/mascara.nii.gz] [--corte N]
```

Deja en `salidas/roi/<caso>/` los archivos `imagen.nii.gz`, `mascara.nii.gz` y `roi_<caso>.png`, e imprime la
ruta de la ROI, el corte usado, Dice/IoU (si hay referencia) y los tiempos por etapa.

## Evaluación

```bash
python -m entrenamiento.evaluar --modelo prostate_mri_anatomy            # 5 casos de prueba
python -m entrenamiento.evaluar --modelo prostate_mri_anatomy --todos    # + 32 casos como dato adicional
```

Salida: `reports/evaluacion/evaluacion_<modelo>_<fecha>.md` y `.csv`. Cifras de
`evaluacion_prostate_mri_anatomy_2026-11-11_32casos.md` (CPU AMD Ryzen 5 5600G):

| Caso (prueba) | Dice | IoU |
|---|---:|---:|
| prostate_13 | 0,9012 | 0,8201 |
| prostate_17 | 0,9097 | 0,8344 |
| prostate_28 | 0,8320 | 0,7123 |
| prostate_34 | 0,9105 | 0,8356 |
| prostate_44 | 0,9090 | 0,8332 |
| **Media ± desv.** | **0,8925 ± 0,0340** | **0,8071 ± 0,0534** |

Meta RF-24 (Dice medio ≥ 0,80) cumplida. Dato adicional en los 32 casos: Dice 0,8736 ± 0,1222, IoU
0,7892 ± 0,1304.

## Rendimiento, verificación de la ROI y errores

```bash
python scripts/medir_rendimiento.py --caso prostate_13 --repeticiones 3 [--dispositivo cpu|cuda]
python scripts/verificar_roi.py [--evaluacion reports/evaluacion/<informe>.csv]
python scripts/analizar_errores.py --peores reports/evaluacion/<informe>_32casos.csv --n 4
```

- `reports/rendimiento/rendimiento_1408_2026-11-07.md`: 13,1–16,0 s por estudio (media 14,1 s con el modelo
  cargado), pico de memoria 2048 MB; RR-01 (≤ 120 s) cumplido.
- `reports/rendimiento/rendimiento_1408_gpu_2026-11-13.md`: en GPU (Tesla T4, Colab) 4,9–6,9 s por estudio
  (media 5,0 s, inferencia 2,3 s). Con `--dispositivo cuda` el script escribe `rendimiento_1408_gpu_<fecha>.md`.
- `reports/roi/verificacion_roi_2026-11-11.md`: en los 5 casos de prueba la máscara tiene la misma forma y afín
  que la imagen, es binaria, la cabecera no tiene texto libre y el Dice recalculado coincide con el del informe.
- `reports/evaluacion/analisis_errores_2026-11-11.md`: análisis de prostate_07, prostate_10, prostate_28 y
  prostate_46 (ver [Limitaciones](limitaciones.md)).

## Aplicación web

Tres procesos: PostgreSQL, la API y la interfaz. Desde la raíz, con la base migrada (ver
[Instalación](instalacion.md)):

```bash
scripts/postgres_local.sh iniciar
cd backend && .venv/bin/uvicorn prosta_ai.api.app:create_app --factory --reload --port 8000   # terminal 1
cd frontend && npm run dev                                                                    # terminal 2
```

Sin activar el entorno, `uvicorn` no está en el `PATH`: se usa `backend/.venv/bin/uvicorn` o
`.venv/bin/python -m uvicorn` desde `backend/`. El proxy de Vite envía `/api` al puerto 8000; si la API va en
otro, se arranca la interfaz con `VITE_API_URL=http://localhost:<puerto> npm run dev`. Con todo en marcha,
`http://localhost:5173` abre la interfaz:

| Ruta | Pantalla | Qué hace |
|---|---|---|
| `/` | Inicio (CU00) | Presenta el proyecto, los pasos y el aviso; con sesión, los últimos estudios y el acceso al asistente |
| `/acceso` | Acceso (CU01) | Alias; crea la cuenta en el primer acceso o pide la contraseña |
| `/cargar` | Cargar estudio (CU02) | Imagen NIfTI o serie DICOM en `.zip` y máscara de referencia NIfTI opcional; al cargar va al estado |
| `/estudios/:id/estado` | Estado (CU03) | Botón «Procesar» y avance de las 5 etapas, consultado cada 2 s; «Ver resultado» al completar |
| `/estudios/:id/roi` | ROI (CU04) | Comparador «Original» / «Original + ROI» con corte, opacidad y zoom sincronizados; «Vista 3D» con la ROI dentro del volumen y un corte axial; «Descargar resultado» y panel «¿Qué estoy viendo?» |
| `/estudios` | Mis estudios (CU05) | Historial con estado y Dice del último trabajo; «Eliminar» con confirmación |
| `/asistente` | Asistente (CU06) | Conversación con el asistente de orientación, sugerencias por tema y su alcance |

`/cargar`, `/estudios/...` y `/asistente` piden sesión; sin ella llevan a `/acceso` y vuelven a la ruta pedida al
ingresar. Con sesión, el panel flotante del asistente está en todas las pantallas salvo `/asistente`. Todas las
pantallas muestran el aviso de uso no diagnóstico en el pie.

Para mostrar la aplicación en un solo proceso, sin PostgreSQL ni Vite, está la demostración
(`scripts/arrancar_demo.sh`, ver [Instalación](instalacion.md) y `docs/despliegue/demo_huggingface.md`).

## API web

```bash
curl http://localhost:8000/api/salud          # {"estado":"ok","version":"0.7.1"}
```

Todas las rutas van bajo `/api`; los errores responden `{"detalle": "..."}` (el 422 añade `campos`). Los
orígenes permitidos por CORS se leen de `PROSTA_CORS_ORIGINS` (separados por comas; por defecto
`http://localhost:5173`). La documentación interactiva queda en `http://localhost:8000/docs`. Uso académico,
no diagnóstico.

### Procesar un estudio por la API (CU03)

Con PostgreSQL activo (`scripts/postgres_local.sh iniciar` y `.venv/bin/alembic upgrade head` desde
`backend/`) y `PROSTA_MODELO_DIR` apuntando a la carpeta de pesos. El paso 1 usa `python`: con el entorno sin
activar, escribir `backend/.venv/bin/python`. Al arrancar, la API marca como `fallido` los trabajos que
quedaron `en proceso` en un cierre anterior y levanta la tarea en segundo plano, que toma los trabajos
`pendiente` de uno en uno (cada `PROSTA_WORKER_INTERVALO_S` segundos si no hay ninguno; se apaga con
`PROSTA_WORKER_ACTIVO=false`).

```bash
# 1. Cuenta y token (el primer acceso crea la cuenta)
TOKEN=$(curl -s -X POST localhost:8000/api/acceso -H 'Content-Type: application/json' \
  -d '{"alias":"estudiante01","contrasena":"clave-segura-1","confirmacion":"clave-segura-1"}' \
  | python -c 'import sys,json; print(json.load(sys.stdin)["token"])')

# 2. Cargar el estudio (la referencia es opcional; sin ella Dice e IoU quedan en null)
curl -s -X POST localhost:8000/api/estudios -H "Authorization: Bearer $TOKEN" \
  -F archivos=@estudio.nii.gz -F referencia=@mascara.nii.gz      # {"id": 1, ..., "estado": "listo para procesar"}
#    o una serie DICOM axial en un .zip (queda "formato": "DICOM"; se guarda solo el NIfTI convertido)
curl -s -X POST localhost:8000/api/estudios -H "Authorization: Bearer $TOKEN" -F archivos=@serie.zip

# 3. Procesar: responde 201 de inmediato con el trabajo pendiente y sus 5 etapas
curl -s -X POST localhost:8000/api/estudios/1/procesar -H "Authorization: Bearer $TOKEN"

# 4. Consultar el trabajo hasta que quede completado o fallido (la interfaz lo hace cada 2 s)
curl -s localhost:8000/api/trabajos/1 -H "Authorization: Bearer $TOKEN"

# 5. Detalle del estudio: estado visible, Dice/IoU del último trabajo y la lista de trabajos
curl -s localhost:8000/api/estudios/1 -H "Authorization: Bearer $TOKEN"
```

| Respuesta | Cuándo |
|---|---|
| `201` | Trabajo creado en `pendiente` |
| `404` «Estudio no encontrado.» / «Trabajo no encontrado.» | No existe o es de otro usuario |
| `409` «El estudio no es compatible y no se puede procesar.» | El estudio quedó `no compatible` |
| `409` «El estudio ya tiene un procesamiento pendiente o en curso.» | Ya hay un trabajo `pendiente` o `en proceso`; tras un `fallido` o un `completado` se puede volver a procesar |

Si una etapa falla, el trabajo trae `etapa_fallida` y `mensaje_error`, y las etapas siguientes quedan en
`pendiente`. Prueba del 26/11/2026 con `prostate_13` (caso público de MSD) y su máscara, en CPU: el trabajo pasó
por `pendiente` → `en proceso` → `completado` en 21,5 s desde «Procesar» (segmentación 17,5 s) y el resultado
quedó con Dice 0,901 e IoU 0,820, igual que en la evaluación del modelo.

### Ver la ROI de un trabajo (CU04)

Cuando el trabajo queda `completado`, dos rutas alimentan la pantalla de resultados:

```bash
# Métricas, número de cortes, forma del volumen y el aviso de uso no diagnóstico
curl -s localhost:8000/api/trabajos/1/resultado -H "Authorization: Bearer $TOKEN"
# {"id_trabajo":1,"codigo":"EST-0001","dice":0.901,"iou":0.82,"tiempo_total_s":17.26,
#  "modelo":{"nombre":"prostate_mri_anatomy","version":"0.3.6"},"cortes":20,"forma":[320,320,20],"aviso":"..."}

# Un corte axial en PNG: la imagen en gris y, encima, la máscara (RGBA, fondo transparente)
curl -s localhost:8000/api/trabajos/1/corte/12 -H "Authorization: Bearer $TOKEN" -o corte.png
curl -s "localhost:8000/api/trabajos/1/corte/12?capa=mascara" -H "Authorization: Bearer $TOKEN" -o roi.png
```

- `dice` e `iou` quedan en `null` si el estudio se cargó sin máscara de referencia.
- `indice` va de `0` a `cortes - 1`. Las dos capas tienen el mismo tamaño (ancho = `forma[0]`, alto =
  `forma[1]`), así que la interfaz las apila; para ver la imagen sin la ROI solo oculta la capa `mascara`.
- El volumen se lee una vez por trabajo y queda en un caché pequeño en memoria (los últimos 4 trabajos):
  mover el deslizador no vuelve a leer el NIfTI.

| Respuesta | Cuándo |
|---|---|
| `404` «Trabajo no encontrado.» | No existe o es de otro usuario |
| `404` «El trabajo no tiene resultado disponible.» | El trabajo no está `completado` |
| `422` «El corte debe estar entre 0 y 19.» | `indice` fuera de rango (el número final depende de `cortes`) |
| `422` «Datos no válidos.» con `campos: ["capa"]` | `capa` no es `imagen` ni `mascara` |

Prueba del 27/11/2026 con `prostate_13` y su máscara: Dice 0,901, 20 cortes, forma `[320, 320, 20]`; los cortes
salen en menos de 10 ms una vez cargado el volumen y, en el corte 12 (el de más máscara), la capa `mascara` tiene
3395 píxeles visibles sobre la próstata y el resto transparente.

### Vista 3D y descarga del resultado (CU04)

```bash
# Superficie de la ROI para el visor 3D: vértices en mm (RAS), caras triangulares y el volumen donde se ubica
curl -s localhost:8000/api/trabajos/1/malla -H "Authorization: Bearer $TOKEN"
# {"vertices":[[...],...],"caras":[[...],...],"espaciado":[0.625,0.625,3.6],"unidades":"mm",
#  "volumen":{"forma":[320,320,20],"afin":[[...],...]}}   forma en vóxeles y afín RAS del volumen completo

# Resultado en .zip: mascara_roi.nii.gz, imagen_roi.png (con el aviso) y resultado.json
curl -s localhost:8000/api/trabajos/1/exportar -H "Authorization: Bearer $TOKEN" -OJ   # EST-0001_trabajo-1.zip
```

Las dos responden `404` «El trabajo no tiene resultado disponible.» si el trabajo no está `completado`, y
`404` «Trabajo no encontrado.» si es de otro usuario. `resultado.json` lleva código anónimo, modelo, Dice, IoU y
tiempos por etapa, nunca el alias ni el nombre del archivo. Con `prostate_13` (29/11/2026) la malla tuvo 9309
vértices y 18 616 triángulos.

### Historial (CU05)

```bash
curl -s localhost:8000/api/estudios -H "Authorization: Bearer $TOKEN"
# [{"id":1,"codigo":"EST-0001","formato":"NIfTI","fecha_carga":"...","estado":"completado",
#   "id_ultimo_trabajo":1,"dice":0.901,"iou":0.82}]
```

Solo los estudios del usuario del token, del más reciente al más antiguo; `[]` si no tiene ninguno.

```bash
# Eliminar un estudio con sus archivos, trabajos y resultados
curl -s -X DELETE localhost:8000/api/estudios/1 -H "Authorization: Bearer $TOKEN" -w "%{http_code}\n"   # 204
```

`404` si no existe o es de otro usuario; `409` «El estudio se está procesando; espere a que termine.» si tiene un
trabajo `pendiente` o `en proceso`.

### Asistente de orientación (CU06)

```bash
curl -s -X POST localhost:8000/api/asistente -H "Authorization: Bearer $TOKEN" -H 'Content-Type: application/json' \
  -d '{"pregunta":"¿Cómo vuelvo a procesar un estudio?","pantalla":"estado"}'
# {"respuesta":"Si el último procesamiento quedó fallido, ...","tema":"procesar_de_nuevo",
#  "sugerencias":[...],"aviso":"...","fuente":"reglas"}

# Con id_trabajo responde con los datos de ese trabajo del usuario
curl -s -X POST localhost:8000/api/asistente -H "Authorization: Bearer $TOKEN" -H 'Content-Type: application/json' \
  -d '{"pregunta":"¿Qué Dice obtuve?","pantalla":"roi","id_trabajo":1}'                  # "tema":"ctx_metricas"
```

Una pregunta de salud, diagnóstico o tratamiento recibe siempre el mismo rechazo con `"tema":"clinico"`. Por
defecto responde el motor por reglas, sin red (`"fuente":"reglas"`). Para que redacte un modelo local de Ollama:

```bash
ollama pull llama3.2
cd backend && PROSTA_ASISTENTE_PROVEEDOR=ollama PROSTA_OLLAMA_MODELO=llama3.2 \
  .venv/bin/uvicorn prosta_ai.api.app:create_app --factory --port 8000
```

La respuesta trae entonces `"fuente":"llm"`; si el texto del modelo tiene lenguaje clínico se reemplaza por el
rechazo y, si Ollama no responde en `PROSTA_OLLAMA_TIMEOUT_S`, contesta el motor por reglas. Errores: `401` sin
token, `404` si `id_trabajo` no es del usuario y `422` con `campos: ["pregunta"]` si la pregunta está vacía o
pasa de 500 caracteres.

## RR-01 por la API

Con la API en marcha y los datos de MSD Task05 en local:

```bash
python scripts/medir_rr01_api.py --url http://localhost:8000 \
  --imagenes datos/Task05_Prostate/imagesTr --etiquetas datos/Task05_Prostate/labelsTr --fecha AAAA-MM-DD
```

Crea una cuenta de prueba con un alias al azar, carga y procesa los 5 casos de prueba con su referencia y
escribe `reports/rendimiento/rr01_api_<fecha>.md`. Resultado del 27/11/2026 (CPU AMD Ryzen 5 5600G, la API con su
tarea en segundo plano): procesamiento desde «Procesar» hasta el resultado con media 15,2 s y máximo 17,5 s; de
punta a punta, contando la carga, media 20,8 s y máximo 24,0 s. RR-01 (≤ 120 s) se cumple en los 5 casos, con
Dice medio 0,892, igual que la evaluación del modelo.

## Prueba de carga

Con la API en marcha y Locust en `.venv-carga/` (ver `tests/carga/README.md`):

```bash
.venv-carga/bin/locust -f tests/carga/locustfile.py UsuarioProcesa --headless -u 1 -r 1 \
  --run-time 3m --host http://localhost:8091 --only-summary
```

Humo del 29/11/2026 contra la versión integrada del ciclo 7 (CPU AMD Ryzen 5 5600G, SQLite temporal): 6
procesamientos completados sin fallos en 3 minutos, «procesar→completado» con mediana 18 s y máximo 32 s
(el primero incluye la carga de los pesos), cortes con mediana de 9 ms.
