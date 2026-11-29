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
