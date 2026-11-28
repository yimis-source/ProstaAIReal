# Instalación

Uso académico, no diagnóstico. Todos los comandos se escriben desde la raíz del repositorio salvo que se indique
otra carpeta.

## Requisitos

- Python 3.12 (`requires-python = ">=3.11,<3.13"` en `backend/pyproject.toml`).
- [uv](https://docs.astral.sh/uv/) o `venv` + `pip`.
- Sin GPU: PyTorch se instala desde el índice de CPU (`[tool.uv.sources]` apunta a `pytorch-cpu`).
- Para la aplicación web: PostgreSQL (`initdb`, `pg_ctl`, `createdb` y `psql` en el `PATH`) y Node.js 20 o
  superior con npm.

Versiones fijadas en `backend/pyproject.toml`:

| Paquete | Versión | Uso |
|---|---|---|
| numpy | 1.26.4 | Arreglos de vóxeles (torch 2.5.1 y MONAI 1.4.0 no admiten numpy 2) |
| scipy | 1.14.1 | Métricas de superficie de la evaluación |
| nibabel | 5.3.2 | Lectura y escritura de NIfTI |
| SimpleITK | 2.4.0 | Componentes conexos; lectura de MetaImage en scripts |
| monai | 1.4.0 | Transformaciones, U-Net, ventana deslizante |
| torch | 2.5.1 | Red neuronal (CPU; CUDA solo en Colab) |
| pillow | 11.1.0 | Imagen de la ROI con aviso y PNG de los cortes |
| fastapi, uvicorn[standard], python-multipart | 0.115.6, 0.34.0, 0.0.20 | API web y carga de archivos |
| pydantic-settings | 2.7.1 | Variables `PROSTA_*` |
| sqlalchemy, psycopg[binary], alembic | 2.0.36, 3.2.3, 1.14.0 | Base de datos y migraciones |
| bcrypt, pyjwt | 4.2.1, 2.10.1 | Contraseñas y token de acceso |
| pytest, httpx | 8.3.4, 0.28.1 | Pruebas (extra `dev`) |

Solo las dependencias directas están fijadas. El repositorio no versiona `uv.lock` ni `.python-version`, así que
las dependencias transitivas se resuelven al instalar y pueden variar de un equipo a otro (ver
[Limitaciones](limitaciones.md)). `uv sync` crea un `backend/uv.lock` local; `.gitignore` no lo excluye, así que aparece en `git status` como
archivo sin seguimiento: no se agrega a los commits.

## Entorno

Guía completa en `docs/entorno_desarrollo.md`.

```bash
cd backend
uv sync --extra dev                 # crea backend/.venv con las dependencias
uv pip install -e . --no-deps       # instala el paquete prosta_ai en modo editable
cd ..
backend/.venv/bin/python -c "import torch, monai, prosta_ai; print(torch.__version__, monai.__version__)"
```

`pyproject.toml` no declara `[build-system]`, así que `uv sync` instala las dependencias pero no el paquete
`prosta_ai`. Las pruebas (`pytest.ini` añade `backend` al `sys.path`), los scripts de `scripts/`, `uvicorn` y
`alembic` (que se arrancan desde `backend/`) funcionan igual, pero `python -m entrenamiento.evaluar` necesita el
paquete instalado. Un `uv sync` posterior lo desinstala: repetir entonces `uv pip install -e . --no-deps`.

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

`PROSTA_PG_PUERTO` (script del clúster) y `PROSTA_TEST_*` (pruebas, ver más abajo) no las lee `config.py`.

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
curl http://localhost:8000/api/salud          # {"estado":"ok","version":"0.6.0"}
```

`uvicorn` está en `backend/.venv/bin/`: sin activar el entorno hay que escribir esa ruta (o
`.venv/bin/python -m uvicorn ...`). Use el puerto 8000: la interfaz en desarrollo envía `/api` a
`http://localhost:8000` (ver la sección siguiente).

### Frontend

```bash
cd frontend
npm ci              # instala las versiones de package-lock.json
npm run dev         # http://localhost:5173
npm run build       # genera dist/; npm run preview lo sirve en http://localhost:4173
```

El proxy de Vite está fijo en `frontend/vite.config.js` (`proxy: { '/api': 'http://localhost:8000' }`), tanto
para `npm run dev` como para `npm run preview`. Si la API corre en otro puerto, hay que cambiar esa línea; el
origen del frontend debe estar en `PROSTA_CORS_ORIGINS` si se sirve desde otra dirección. Detalle de rutas y
pantallas en `frontend/README.md`.

## Pruebas

`pytest.ini` define `testpaths = tests backend/tests` y `pythonpath = . backend`:

```bash
backend/.venv/bin/python -m pytest -q
```

Sin variables de entorno pasan 229 pruebas y se omiten 12 (las de PostgreSQL y la del modelo real). Carpetas:

- `tests/`: scripts de datos (anonimización, control de calidad, división, inventario) y de medición
  (`medir_rendimiento.py`, `medir_rr01_api.py`).
- `backend/tests/pipeline/`: io, validadores, pipeline base, ROI, evaluación y visualización, con volúmenes
  sintéticos (`datos_sinteticos.py`); no necesitan datos reales ni pesos.
- `backend/tests/entrenamiento/`: comprobaciones de `entrenamiento/entrenar.py`.
- `backend/tests/storage/`: almacenamiento privado y resolución de rutas de `config.py`.
- `backend/tests/db/`: modelos, repositorios y migraciones `0001` y `0002`, con SQLite.
- `backend/tests/processing/`: servicio de procesamiento y repositorios de trabajos con un pipeline falso; la
  toma de trabajos con dos procesos en PostgreSQL y un caso real con el modelo, ambos opcionales.
- `backend/tests/api/`: todas las rutas con `TestClient` y SQLite (acceso, estudios, procesamiento, resultado y
  cortes, historial, salud).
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

Con la variable pasan 240 y solo se omite la prueba del modelo real. Las de integración recorren la API real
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
