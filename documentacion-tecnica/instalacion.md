# Instalación

Uso académico, no diagnóstico. Todos los comandos se escriben desde la raíz del repositorio salvo que se indique
otra carpeta.

## Requisitos

- Python 3.12 (`requires-python = ">=3.11,<3.13"` en `backend/pyproject.toml`).
- [uv](https://docs.astral.sh/uv/) o `venv` + `pip`.
- Sin GPU: PyTorch se instala desde el índice de CPU (`[tool.uv.sources]` apunta a `pytorch-cpu`).
- Para la aplicación web: PostgreSQL (`initdb`, `pg_ctl`, `createdb` y `psql` en el `PATH`) y Node.js 20 o
  superior con npm. La demostración (ver más abajo) usa SQLite y no necesita PostgreSQL.

Versiones fijadas en `backend/pyproject.toml`:

| Paquete | Versión | Uso |
|---|---|---|
| numpy | 1.26.4 | Arreglos de vóxeles (torch 2.5.1 y MONAI 1.4.0 no admiten numpy 2) |
| scipy | 1.14.1 | Métricas de superficie de la evaluación |
| nibabel | 5.3.2 | Lectura y escritura de NIfTI |
| SimpleITK | 2.4.0 | Componentes conexos; lectura de series DICOM del `.zip`; MetaImage en scripts |
| monai | 1.4.0 | Transformaciones, U-Net, ventana deslizante |
| torch | 2.5.1 | Red neuronal (CPU; CUDA solo en Colab) |
| pillow | 11.1.0 | Imagen de la ROI con aviso y PNG de los cortes |
| fastapi, uvicorn[standard], python-multipart | 0.115.6, 0.34.0, 0.0.20 | API web y carga de archivos |
| pydantic-settings | 2.7.1 | Variables `PROSTA_*` |
| sqlalchemy, psycopg[binary], alembic | 2.0.36, 3.2.3, 1.14.0 | Base de datos y migraciones |
| bcrypt, pyjwt | 4.2.1, 2.10.1 | Contraseñas y token de acceso |
| httpx | 0.28.1 | Cliente HTTP del proveedor Ollama del asistente (dependencia de ejecución); también lo usa `TestClient` |
| pytest | 8.3.4 | Pruebas (extra `dev`) |

`backend/uv.lock` está versionado: fija también las dependencias transitivas, así que `uv sync`
instala lo mismo en todos los equipos. Si alguien cambia `backend/pyproject.toml`, regenera el lock desde
`backend/` con `uv lock` y lo comprueba con `uv lock --check` antes del commit.

## Entorno

Guía completa en `docs/entorno_desarrollo.md`.

```bash
cd backend
uv sync --extra dev                 # crea backend/.venv con las versiones de uv.lock y el paquete prosta_ai
cd ..
backend/.venv/bin/python -c "import torch, monai, prosta_ai; print(torch.__version__, monai.__version__, prosta_ai.__version__)"
# 2.5.1+cpu 1.4.0 0.7.1
```

`backend/pyproject.toml` declara `[build-system]` (setuptools), así que `uv sync` instala también el paquete
`prosta_ai` en modo editable: no hace falta ningún paso aparte, y `python -m entrenamiento.evaluar` lo encuentra.
`uv sync --locked` falla si el lock no corresponde a `pyproject.toml` (es lo que usa el `Dockerfile`).

Con `venv` + `pip` (por ejemplo, Windows sin WSL) el paquete queda instalado de una vez:
`py -3.12 -m venv backend\.venv` y
`backend\.venv\Scripts\pip install -e backend[dev] --extra-index-url https://download.pytorch.org/whl/cpu`.

## Datos y modelo

No se versionan (`.gitignore` excluye `datos/`, `modelos/`, `salidas/`, `almacenamiento/`, `*.nii*`, `*.dcm`,
`*.pt`, etc.).

```bash
backend/.venv/bin/python scripts/descargar_datos.py    # MSD Task05_Prostate en datos/ + datos/FUENTE.md
backend/.venv/bin/python scripts/descargar_modelo.py   # modelos/prostate_mri_anatomy + preparacion.json
```

Prostate158 y PROMISE12 requieren registro y se descargan a mano (`docs/datos/procedimiento_descarga.md`).

## Aplicación web

La aplicación usa PostgreSQL para los datos estructurados (usuarios, estudios, archivos, modelos, trabajos,
etapas y resultados) y guarda los archivos en disco, en `almacenamiento/`; la base solo conserva la ruta y la
huella SHA-256 de cada archivo (RB-01, RB-02). Las dependencias del backend son las del entorno anterior.

### PostgreSQL local

`scripts/postgres_local.sh` crea y arranca un clúster propio en `.pgdata/` (ignorado por git), sin permisos de
administrador ni Docker.

```bash
scripts/postgres_local.sh iniciar   # initdb la primera vez, arranca y crea la base prosta_ai
scripts/postgres_local.sh estado
scripts/postgres_local.sh detener
```

- Puerto 5433, usuario `prosta`, base `prosta_ai`, autenticación `trust` solo para desarrollo.
- Para otro puerto: `PROSTA_PG_PUERTO=5434 scripts/postgres_local.sh iniciar`. El script solo usa esa variable
  para el servidor: hay que poner el mismo puerto en `PROSTA_DATABASE_URL` (en `backend/.env` o en el entorno),
  en `PROSTA_TEST_DATABASE_URL` y en el `-p` de `createdb` y `psql` de esta página, que usan 5433.
- Escucha solo por TCP en `localhost`; no crea socket Unix, porque una ruta de repositorio larga supera el
  límite de 107 bytes del socket. Por eso `psql` necesita `-h localhost -p 5433 -U prosta`.
- El registro del servidor queda en `.pgdata/servidor.log`.

### Variables PROSTA_*

`backend/prosta_ai/config.py` lee las variables con prefijo `PROSTA_` del entorno o de `backend/.env`
(copiar `backend/.env.example`; `.env` no se sube). Las rutas relativas se resuelven desde la carpeta
`backend/`, sin importar desde dónde se arranque la aplicación:

| Variable | Valor por defecto | Uso |
|---|---|---|
| `PROSTA_DATABASE_URL` | `postgresql+psycopg://prosta@localhost:5433/prosta_ai` | Conexión a la base (el puerto debe coincidir con el del clúster) |
| `PROSTA_STORAGE_DIR` | `../almacenamiento` | Archivos subidos y resultados (privado, fuera de la base) |
| `PROSTA_SECRET_KEY` | `cambiar-esta-clave-en-desarrollo` | Clave para firmar el token de acceso; cambiarla fuera de desarrollo |
| `PROSTA_TOKEN_HORAS` | `8` | Horas de vigencia del token de acceso |
| `PROSTA_MAX_UPLOAD_MB` | `50` | Tamaño máximo por archivo (RF-03) |
| `PROSTA_MAX_ESTUDIO_MB` | `150` | Tamaño máximo por estudio (RF-03) |
| `PROSTA_MODELO_NOMBRE` | `prostate_mri_anatomy` | Modelo de segmentación |
| `PROSTA_MODELO_DIR` | `../modelos` | Carpeta de pesos |
| `PROSTA_CORS_ORIGINS` | `http://localhost:5173` | Orígenes del frontend, separados por coma |
| `PROSTA_WORKER_ACTIVO` | `true` | Arranca con la API la tarea en segundo plano que corre los trabajos pendientes (CU03) |
| `PROSTA_WORKER_INTERVALO_S` | `2.0` | Segundos entre consultas de la tarea cuando no hay trabajos pendientes |
| `PROSTA_FRONTEND_DIR` | sin valor | Carpeta de la interfaz compilada (`frontend/dist`); si se da, la API la sirve en `/` (demostración) |
| `PROSTA_ASISTENTE_PROVEEDOR` | `reglas` | Asistente CU06: `reglas` (motor determinista, sin red) u `ollama` (modelo local, opcional) |
| `PROSTA_OLLAMA_URL` | `http://localhost:11434` | Dirección de Ollama; solo con `PROSTA_ASISTENTE_PROVEEDOR=ollama` |
| `PROSTA_OLLAMA_MODELO` | `llama3.2` | Modelo de Ollama que redacta la respuesta |
| `PROSTA_OLLAMA_TIMEOUT_S` | `20.0` | Segundos de espera; si Ollama no responde, contesta el motor por reglas |

`PROSTA_PG_PUERTO` (script del clúster), `PROSTA_DEMO_DATOS` y `PROSTA_DEMO_PUERTO` (script de la
demostración) y `PROSTA_TEST_*` (pruebas, ver más abajo) no las lee `config.py`.

### Migraciones

El esquema se crea con Alembic (`backend/migrations/versions/0001_esquema_inicial.py` y
`0002_resultado_rutas_salida.py`, que añade `ruta_imagen` y `ruta_roi` a `resultado`), desde `backend/`:

```bash
cd backend
.venv/bin/alembic upgrade head      # crea las tablas (0001 y 0002)
.venv/bin/alembic current           # debe mostrar 0002 (head)
.venv/bin/alembic downgrade base    # borra las tablas
```

La URL sale de `PROSTA_DATABASE_URL`; para otra base sin tocar `.env`:
`.venv/bin/alembic -x url=postgresql+psycopg://... upgrade head`. Cualquier cambio en `prosta_ai/models.py`
necesita una migración nueva.

### Arrancar la API

Desde `backend/`, con la base migrada y `PROSTA_MODELO_DIR` apuntando a la carpeta de pesos:

```bash
cd backend
.venv/bin/uvicorn prosta_ai.api.app:create_app --factory --port 8000
curl http://localhost:8000/api/salud          # {"estado":"ok","version":"0.7.1"}
```

`uvicorn` está en `backend/.venv/bin/`: sin activar el entorno hay que escribir esa ruta (o
`.venv/bin/python -m uvicorn ...`). La interfaz en desarrollo envía `/api` a `http://localhost:8000` salvo que se
indique otra dirección con `VITE_API_URL` (ver la sección siguiente).

### Frontend

```bash
cd frontend
npm ci              # instala las versiones de package-lock.json
npm run dev         # http://localhost:5173
npm run build       # genera dist/; npm run preview lo sirve en http://localhost:4173
```

`frontend/vite.config.js` envía `/api` a la dirección de `VITE_API_URL` (variable de entorno o archivo
`frontend/.env` / `.env.local`; por defecto `http://localhost:8000`), tanto en `npm run dev` como en
`npm run preview`. Se escribe solo la dirección base, sin `/api`:

```bash
VITE_API_URL=http://localhost:8010 npm run dev   # API en el puerto 8010
```

El origen del frontend debe estar en `PROSTA_CORS_ORIGINS` si se sirve desde otra dirección. `npm ci` instala
también three.js, que usa el visor 3D. Detalle de rutas y pantallas en `frontend/README.md`.

## Demostración en un solo proceso

Para mostrar la aplicación sin PostgreSQL ni Vite, `scripts/arrancar_demo.sh` aplica las migraciones en SQLite y
arranca uvicorn en `0.0.0.0`; la API sirve además la interfaz compilada en `/`. Lo usa el `Dockerfile` de la raíz
(publicado en Azure Container Apps; guía de Hugging Face Spaces en `docs/despliegue/demo_huggingface.md`) y sirve también sin contenedor:

```bash
(cd frontend && npm ci && npm run build)                 # interfaz en frontend/dist
(cd backend && uv sync --locked)                         # entorno con las versiones de uv.lock
backend/.venv/bin/python scripts/descargar_modelo.py     # pesos en modelos/ (no se versionan)

PYTHON=backend/.venv/bin/python \
PROSTA_SECRET_KEY="$(python3 -c 'import secrets; print(secrets.token_urlsafe(48))')" \
PROSTA_DEMO_DATOS=/tmp/prosta-demo \
scripts/arrancar_demo.sh                                 # http://localhost:7860
```

| Variable | Valor por defecto | Uso |
|---|---|---|
| `PROSTA_SECRET_KEY` | obligatoria | 32 caracteres o más y distinta de la de desarrollo; si no, el script no arranca |
| `PROSTA_DEMO_DATOS` | `${TMPDIR:-/tmp}/prosta-demo` | Carpeta de la base `prosta_demo.db` y del almacenamiento; se borra a mano al terminar |
| `PROSTA_DEMO_PUERTO` | `7860` | Puerto de uvicorn |
| `PROSTA_FRONTEND_DIR` | `frontend/dist` | Interfaz compilada; si no existe, avisa y sirve solo la API |
| `PROSTA_MODELO_DIR` | `modelos` | Carpeta de pesos (la que contiene `prostate_mri_anatomy/`) |
| `PYTHON` | `python` | Intérprete con el entorno del backend |

El asistente queda en `reglas` (no llama a ningún servicio). En el contenedor los datos viven en el disco del
contenedor y se pierden al reiniciarlo: es solo una demostración, con casos públicos de prueba.

## Pruebas

`pytest.ini` define `testpaths = tests backend/tests` y `pythonpath = . backend`:

```bash
backend/.venv/bin/python -m pytest -q
```

En la versión integrada del ciclo 7 (29/11, `v0.7.1`), sin variables de entorno, hay 407 pruebas: pasan 394 y se
omiten 13 (las 12 de PostgreSQL y la del modelo real). Carpetas:

- `tests/`: scripts de datos (anonimización, control de calidad, división, inventario) y de medición
  (`medir_rendimiento.py`, `medir_rr01_api.py`).
- `backend/tests/pipeline/`: io, lectura y conversión de DICOM, validadores, pipeline base, ROI, evaluación y
  visualización, con volúmenes sintéticos (`datos_sinteticos.py`); no necesitan datos reales ni pesos.
- `backend/tests/entrenamiento/`: comprobaciones de `entrenamiento/entrenar.py`.
- `backend/tests/storage/`: almacenamiento privado y resolución de rutas de `config.py`.
- `backend/tests/db/`: modelos, repositorios y migraciones `0001` y `0002`, con SQLite.
- `backend/tests/processing/`: servicio de procesamiento y repositorios de trabajos con un pipeline falso; la
  toma de trabajos con dos procesos en PostgreSQL y un caso real con el modelo, ambos opcionales.
- `backend/tests/api/`: todas las rutas con `TestClient` y SQLite (acceso, estudios NIfTI y DICOM,
  procesamiento, resultado y cortes, malla, eliminar y exportar, historial, asistente, interfaz estática, salud).
- `backend/tests/assistant/`: motor por reglas, filtro clínico y proveedor Ollama con un transporte falso.
- `backend/tests/integracion/`: la API real contra PostgreSQL.

### Pruebas con PostgreSQL

Las pruebas de `backend/tests/db/` (comparación de la migración), `backend/tests/processing/`
(`test_procesamiento_cola_postgresql.py`) y `backend/tests/integracion/` corren contra PostgreSQL si se define
`PROSTA_TEST_DATABASE_URL`, con una base aparte que las pruebas vacían:

```bash
scripts/postgres_local.sh iniciar
createdb -h localhost -p 5433 -U prosta prosta_ai_pruebas      # solo la primera vez
PROSTA_TEST_DATABASE_URL=postgresql+psycopg://prosta@localhost:5433/prosta_ai_pruebas \
  backend/.venv/bin/python -m pytest -q
```

Con la variable corren también esas 12 y solo se omite la prueba del modelo real. Las de integración recorren la API real
(cuenta, ingreso, carga con y sin referencia, rechazos, estudio ajeno) con el esquema de la migración y una
carpeta temporal; cada una deja la base vacía (`alembic downgrade base`) y se niega a correr si el nombre de la
base no contiene «prueba». Detalle en `backend/tests/integracion/README.md`.

### Prueba con el modelo real

`backend/tests/processing/test_procesamiento_real.py` procesa un caso con los pesos reales. Sin estas
variables se omite siempre:

| Variable | Valor |
|---|---|
| `PROSTA_TEST_MODELO_DIR` | Carpeta de modelos (la que contiene `prostate_mri_anatomy/`) |
| `PROSTA_TEST_CASO` | Imagen `.nii.gz` de un caso, por ejemplo `datos/Task05_Prostate/imagesTr/prostate_13.nii.gz` |
| `PROSTA_TEST_REFERENCIA` | Opcional; si falta, se busca `../labelsTr/<mismo nombre>` junto al caso |

```bash
PROSTA_TEST_MODELO_DIR=modelos \
PROSTA_TEST_CASO=datos/Task05_Prostate/imagesTr/prostate_13.nii.gz \
  backend/.venv/bin/python -m pytest -q backend/tests/processing/test_procesamiento_real.py
```

### Prueba de carga

`tests/carga/locustfile.py` recorre la API con Locust (procesar un caso de prueba y navegar el historial), desde
un entorno aparte `.venv-carga/` que no se versiona. Instrucciones en `tests/carga/README.md`.
