# Prueba de carga con Locust (tarea 1815)

Uso académico y experimental; los resultados de Prosta-AI no son un diagnóstico.

`locustfile.py` lanza contra una API ya levantada dos tipos de usuario:

| Usuario | Recorrido |
|---|---|
| `UsuarioProcesa` | El de `scripts/medir_rr01_api.py`: verifica un alias al azar y accede (primer acceso), carga uno de los 5 casos de prueba de MSD Task05 con su máscara (`POST /api/estudios`), pulsa «Procesar», consulta el trabajo cada 2 s hasta `completado` o `fallido`, pide `/resultado` y 5 cortes. Registra la métrica propia **«procesar→completado»** (tipo `CU04`): desde «Procesar» hasta que el trabajo queda en un estado final |
| `UsuarioNavega` | Solo navega: historial, detalle de un estudio completado, su resultado y 5 cortes. Entra con `PROSTA_CARGA_ALIAS` y `PROSTA_CARGA_CONTRASENA` si se dan; si no, con una cuenta que ya terminó un procesamiento en el mismo proceso de Locust (mientras no haya ninguna, recorre un historial vacío) |

Los dos pesan lo mismo (`weight = 1`).

## Entorno

Locust va en un entorno aparte, `.venv-carga/` en la raíz (está en `.gitignore`), para no tocar las versiones
fijadas del backend:

```bash
uv venv .venv-carga --python 3.12
uv pip install --python .venv-carga/bin/python locust
```

## Datos

Por defecto lee `imagesTr/prostate_{13,17,28,34,44}.nii.gz` y la máscara del mismo nombre en `labelsTr` de
`/home/yimis/Desktop/code/university-projects/prosta-ai/prostaAI/datos/Task05_Prostate`. En otro equipo:

| Variable | Uso |
|---|---|
| `PROSTA_CARGA_IMAGENES`, `PROSTA_CARGA_ETIQUETAS` | Carpetas `imagesTr` y `labelsTr` de MSD Task05 |
| `PROSTA_CARGA_CASOS` | Casos separados por comas (por defecto los 5 de prueba) |
| `PROSTA_CARGA_ESPERA_MAX_S` | Espera máxima por trabajo (900 s) |

Los archivos se suben como `imagen.nii.gz` y `referencia.nii.gz`; el script no copia datos.

## Ejecutar

Con la API arriba (por ejemplo en el puerto 8091), desde la raíz del repositorio:

```bash
mkdir -p reports/carga
# Humo: un solo usuario que procesa, 3 minutos
.venv-carga/bin/locust -f tests/carga/locustfile.py UsuarioProcesa --headless -u 1 -r 1 \
  --run-time 3m --host http://localhost:8091 --only-summary --csv reports/carga/humo

# Los dos tipos, por ejemplo 10 usuarios durante 10 minutos
.venv-carga/bin/locust -f tests/carga/locustfile.py --headless -u 10 -r 1 \
  --run-time 10m --host http://localhost:8091 --csv reports/carga/carga
```

Sin `--headless`, `locust -f tests/carga/locustfile.py --host ...` abre la interfaz web en
`http://localhost:8089`. Con `-u 1` y sin nombrar la clase, Locust elige una sola de las dos: para el humo del
procesamiento conviene nombrar `UsuarioProcesa`.

La API procesa un trabajo a la vez en CPU: con varios usuarios que procesan, «procesar→completado» incluye la
espera en cola. Un SQLite temporal basta para el humo; para medir carga conviene PostgreSQL, como en la aplicación
web (ver `documentacion-tecnica/instalacion.md`).

## Fase C (29/11/2026): carga y estrés repetidos sobre la versión final

`escenarios_fase_c.py` hereda las dos clases de `locustfile.py` (sin cambiarlo) y fija la mezcla de cada caso con
`PROSTA_FASE_C`:

| Valor | Caso | Usuarios |
|---|---|---|
| `CAR03` | CP-CAR-03 | 1 `UsuarioProcesa` y 10 `UsuarioNavega` (`-u 11`); los que navegan entran con `PROSTA_CARGA_ALIAS` y `PROSTA_CARGA_CONTRASENA`, una cuenta con 3 estudios completados |
| `EST01` | CP-EST-01 | Rampa de `UsuarioProcesa`: 5, 10, 15 y 20 usuarios, 3 min por escalón (`LoadTestShape`; no hace falta `-u`) |
| `EST03` | CP-EST-03 | 3 `UsuarioProcesa` y 3 `UsuarioNavega` (`-u 6`) mientras se detiene PostgreSQL |

`monitor_proc.py <pid de uvicorn> <salida.csv>` lee `/proc` cada 5 s (CPU total, CPU y RSS de uvicorn y CPU de
Locust) y se detiene con `kill`. Con la CPU total y la de los dos procesos se estima si otra carga del equipo
interfirió con la medición. Resultados: `reports/rendimiento/carga_estres_2026-11-29_fase_c.md`.

Para el estrés de la fase C, con el entorno del backend (necesitan `httpx`, `nibabel` y `numpy`):

- `estres_subidas.py <url> <carpeta temporal> <carpeta de almacenamiento> <pid de uvicorn> <salida.json>`
  (CP-EST-02): genera un NIfTI de ruido de 60 MB y un `.nii.gz` de 1 MB que se descomprime a 219 MB, hace 10 subidas
  simultáneas de cada uno con un sondeo de `GET /api/estudios` cada 0,25 s, compara el almacenamiento y `/tmp` antes
  y después y anota la memoria de uvicorn. Borra los archivos al terminar.
- `sonda_estres.py <url> <segundos> <salida.csv>` (CP-EST-03): cada segundo pide `GET /api/estudios` con sesión y
  `GET /api/salud`, y anota código, tiempo y un trozo del cuerpo, para ver qué recibe el usuario mientras
  PostgreSQL está detenido (`pg_ctl stop -m fast`) y cuándo se recupera.
