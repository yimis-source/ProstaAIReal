# Arquitectura

## Estructura de carpetas

```
backend/
  pyproject.toml            paquete prosta-ai 0.6.0 y versiones fijadas
  alembic.ini, migrations/  migraciones del esquema (0001 esquema inicial, 0002 rutas de salida)
  .env.example              plantilla de las variables PROSTA_* (backend/.env no se sube)
  prosta_ai/
    constantes.py           AVISO_EXPERIMENTAL, estados del trabajo y mensajes
    config.py               Settings (variables PROSTA_*)
    db.py, models.py        motor y sesiones de SQLAlchemy; tablas del modelo de datos
    seguridad.py            hash bcrypt y token JWT del acceso
    storage.py              almacenamiento privado de archivos en disco
    repositories/           acceso a datos por tabla (usuarios, estudios, archivos, modelos, trabajos, resultados)
    processing/             servicio que corre un trabajo con el pipeline y guarda su avance
    api/                    aplicación FastAPI: rutas, admisión de archivos, tarea en segundo plano
    pipeline/               etapas del procesamiento (ver codigo.md)
    recursos/               fuente DejaVu Sans y su licencia (texto del aviso)
  tests/                    pipeline, entrenamiento, almacenamiento, base, procesamiento, API e integración
frontend/                   interfaz React + Vite (src/pages, src/components, src/api)
scripts/                    datos, control de calidad, ROI, rendimiento, RR-01 por la API, PostgreSQL local
entrenamiento/              división por paciente, evaluación, ajuste fino y cuaderno de Colab
reports/                    informes generados: datos/, calidad/, division/, evaluacion/, rendimiento/, roi/
tests/                      pruebas de los scripts de datos y de medición
docs/, docs-tecnicos/       documentación de gestión, requisitos, contrato de la API, diseño, datos y modelo
datos/, modelos/, salidas/  locales, fuera de git (.gitignore)
almacenamiento/, .pgdata/   archivos de la aplicación y clúster PostgreSQL local, fuera de git
```

## Componentes

- **Paquete `prosta_ai.pipeline`:** núcleo reutilizable. `base.Segmentation3DPipeline` ejecuta cinco etapas en
  orden fijo y comparte el estado en un `PipelineContext`.
- **Modelo:** carpeta `modelos/<nombre>/` con `preparacion.json` y pesos. `factory.build_pipeline` elige la
  estrategia de segmentación a partir de esa carpeta.
- **API (`prosta_ai.api`):** `app.create_app` arma la aplicación FastAPI, el formato común de error
  `{"detalle": ...}`, CORS y las rutas bajo `/api`. Salvo salud y acceso, todas piden el usuario del token
  (`deps.usuario_actual`) y solo devuelven estudios y trabajos de ese usuario.
- **Procesamiento en segundo plano:** `segundo_plano.TareaProcesamiento` es un hilo del mismo proceso de la API.
  Toma el trabajo pendiente más antiguo (en PostgreSQL con `FOR UPDATE SKIP LOCKED`) y llama a
  `ServicioProcesamiento`, que corre el pipeline, guarda las salidas y deja el estado de cada etapa en la base. Al
  arrancar, los trabajos que quedaron `en proceso` pasan a `fallido`.
- **Base de datos:** PostgreSQL con siete tablas (`usuario`, `estudio`, `archivo`, `modelo`, `trabajo`,
  `etapa_trabajo`, `resultado`), creadas por Alembic. Las pruebas unitarias usan SQLite.
- **Almacenamiento privado:** `storage.AlmacenamientoPrivado` guarda los archivos en
  `<PROSTA_STORAGE_DIR>/estudios/<EST-0001>/` (`imagen.nii.gz`, `referencia.nii.gz`) y las salidas de cada trabajo
  en `trabajo-<id>/` (`volumen.nii.gz`, `mascara.nii.gz`, `roi.png`). El nombre original del archivo no se usa ni
  se guarda; la base conserva la ruta relativa, el tamaño y el SHA-256.
- **Frontend (`frontend/`):** aplicación React de una sola página. En desarrollo, Vite envía `/api` a
  `http://localhost:8000`. Pide el estado del trabajo cada 2 s y los cortes de la ROI como PNG.
- **Scripts (`scripts/`) y entrenamiento (`entrenamiento/`):** clientes de línea de comandos. Los de datos
  trabajan sobre `datos/`; los de ROI, evaluación y rendimiento usan `build_pipeline`, la misma ruta que usa la
  aplicación web. `scripts/medir_rr01_api.py` mide RR-01 contra una API en marcha.
- **Informes (`reports/`):** salida en Markdown/CSV; solo cifras, nunca imágenes de pacientes.

```mermaid
flowchart LR
    U[Navegador<br/>React + Vite] -- /api con token Bearer --> A[API FastAPI<br/>prosta_ai.api]
    A --> DB[(PostgreSQL<br/>Alembic 0001, 0002)]
    A --> AL[(almacenamiento/<br/>estudios/EST-xxxx)]
    A --> T[Tarea en segundo plano<br/>TareaProcesamiento]
    T --> SP[ServicioProcesamiento]
    SP --> P[prosta_ai.pipeline<br/>build_pipeline]
    M[(modelos/prostate_mri_anatomy<br/>preparacion.json + pesos)] --> P
    SP --> DB
    SP --> AL
```

```mermaid
flowchart LR
    D[(datos/ NIfTI<br/>MSD Task05)] --> S[scripts de datos<br/>inventario, calidad, conversión, fuga]
    S --> R1[reports/datos, calidad, division]
    D --> DIV[entrenamiento/division.py<br/>division_task05.json]
    M[(modelos/prostate_mri_anatomy<br/>preparacion.json + pesos)] --> P[prosta_ai.pipeline<br/>build_pipeline]
    D --> P
    DIV --> EV[entrenamiento/evaluar.py]
    P --> EV --> R2[reports/evaluacion]
    P --> GR[scripts/generar_roi.py] --> O[salidas/roi: imagen, máscara, PNG con aviso]
    P --> VR[scripts/verificar_roi.py] --> R3[reports/roi]
    P --> MR[scripts/medir_rendimiento.py] --> R4[reports/rendimiento]
    API[API en marcha] --> RR[scripts/medir_rr01_api.py] --> R4
```

## Capas del backend

```mermaid
flowchart TB
    rutas[api/: salud, acceso, estudios, historial, trabajos] --> deps[api/deps.py<br/>sesion, usuario_actual]
    rutas --> adm[api/admision.py<br/>NIfTI y cabecera limpia]
    rutas --> vol[api/volumenes.py<br/>CacheVolumenes]
    rutas --> repos[repositories/]
    rutas --> storage[storage.py<br/>AlmacenamientoPrivado]
    deps --> seg[seguridad.py<br/>bcrypt, JWT]
    tarea[api/segundo_plano.py<br/>TareaProcesamiento] --> serv[processing/service.py<br/>ServicioProcesamiento]
    serv --> repos
    serv --> storage
    serv --> pipe[pipeline/<br/>build_pipeline]
    vol --> vis[pipeline/visualizacion.py]
    repos --> models[models.py + db.py<br/>SQLAlchemy]
```

## Módulos del pipeline

```mermaid
flowchart TB
    factory[factory.py<br/>build_pipeline, model_info] --> base[base.py<br/>BasePipeline / Segmentation3DPipeline]
    factory --> seg[segmentation.py<br/>create_strategy, PretrainedUNetStrategy]
    base --> io[io.py<br/>load_volume, save_nifti]
    base --> val[validators.py<br/>detailed_validation]
    base --> prep[preparation.py<br/>prepare_volume]
    base --> seg
    base --> roi[roi.py<br/>mask_to_original_space]
    base --> ev[evaluation.py<br/>dice, iou]
    base --> prog[progress.py<br/>PipelineProgress, TimingRecorder]
    seg --> prep
    roi --> prep
    io & val & prep & seg & roi --> err[errors.py<br/>StageError]
    err --> st[stages.py<br/>nombres de etapas]
    vis[visualizacion.py<br/>guardar_imagen_roi] --> const[constantes.py<br/>AVISO_EXPERIMENTAL]
    vis -. lee imagen.nii.gz y mascara.nii.gz .-> base
```

Patrones usados (declarados en los docstrings): Template Method (`base.py`), Chain of Responsibility
(`validators.py`), Adapter (`io.py`), Strategy + Factory Method (`segmentation.py`), Observer (`progress.py`,
que en la aplicación implementa `ObservadorEtapas` para guardar cada etapa en la base), Strategy + Decorator
(`visualizacion.py`, cuyos renderizadores de capa usa también la ruta de cortes de la API) y Facade
(`processing/service.py`).
