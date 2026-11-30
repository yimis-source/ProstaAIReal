# Arquitectura

## Estructura de carpetas

```
backend/
  pyproject.toml            paquete prosta-ai 0.7.1, versiones fijadas y [build-system]
  uv.lock                   versiones exactas de todas las dependencias (versionado)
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
    api/                    aplicación FastAPI: rutas, admisión de archivos, tarea en segundo plano, interfaz estática
    assistant/              asistente de orientación CU06: base de conocimiento, motor por reglas, filtro, Ollama
    pipeline/               etapas del procesamiento (ver codigo.md)
    recursos/               fuente DejaVu Sans y su licencia (texto del aviso)
  tests/                    pipeline, entrenamiento, almacenamiento, base, procesamiento, API e integración
frontend/                   interfaz React + Vite + three.js (src/pages, src/components, src/api)
scripts/                    datos, control de calidad, ROI, rendimiento, RR-01 por la API, PostgreSQL local, demostración
Dockerfile, .dockerignore   contenedor de la demostración (interfaz compilada + API + SQLite)
entrenamiento/              división por paciente, evaluación, ajuste fino y cuaderno de Colab
reports/                    informes generados: datos/, calidad/, division/, evaluacion/, rendimiento/, roi/
tests/                      pruebas de los scripts de datos y de medición; carga/ con Locust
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
  (`deps.usuario_actual`) y solo devuelven, borran o exportan estudios y trabajos de ese usuario. Si se da
  `PROSTA_FRONTEND_DIR`, monta además la interfaz compilada en `/` (después de `/api`, así que un `/api/...`
  inexistente sigue respondiendo un 404 en JSON y una ruta de React recibe `index.html`).
- **Admisión de DICOM:** la imagen puede llegar como una serie DICOM en `.zip`. `pipeline/dicom.py` la extrae en
  una carpeta temporal que se borra siempre (con nombres propios y control de rutas y tamaño), la lee con
  SimpleITK y la convierte en memoria a un NIfTI con solo vóxeles y geometría. Lo que se guarda es ese NIfTI; el
  estudio queda con `formato = "DICOM"`, pero el pipeline siempre lee NIfTI.
- **Asistente (`prosta_ai.assistant`):** `POST /api/asistente` pasa la pregunta por el filtro clínico y el motor
  por reglas, que elige un tema de la base de conocimiento; con `id_trabajo` responde con los datos de ese
  trabajo del usuario (estado, etapas, error, Dice, IoU, cortes). Con `PROSTA_ASISTENTE_PROVEEDOR=ollama`, un
  modelo local redacta la respuesta detrás de los mismos filtros y, si falla, responde el motor.
- **Procesamiento en segundo plano:** `segundo_plano.TareaProcesamiento` es un hilo del mismo proceso de la API.
  Toma el trabajo pendiente más antiguo (en PostgreSQL con `FOR UPDATE SKIP LOCKED`) y llama a
  `ServicioProcesamiento`, que corre el pipeline, guarda las salidas y deja el estado de cada etapa en la base. Al
  arrancar, los trabajos que quedaron `en proceso` pasan a `fallido`.
- **Base de datos:** PostgreSQL con siete tablas (`usuario`, `estudio`, `archivo`, `modelo`, `trabajo`,
  `etapa_trabajo`, `resultado`), creadas por Alembic. Las pruebas unitarias usan SQLite.
- **Almacenamiento privado:** `storage.AlmacenamientoPrivado` guarda los archivos en
  `<PROSTA_STORAGE_DIR>/estudios/<EST-0001>/` (`imagen.nii.gz`, `referencia.nii.gz`) y las salidas de cada trabajo
  en `trabajo-<id>/` (`volumen.nii.gz`, `mascara.nii.gz`, `roi.png`). El nombre original del archivo no se usa ni
  se guarda; la base conserva la ruta relativa, el tamaño y el SHA-256. Al eliminar un estudio, la carpeta se
  aparta antes de confirmar en la base y vuelve a su sitio si la base falla.
- **Frontend (`frontend/`):** aplicación React de una sola página. En desarrollo, Vite envía `/api` a
  `VITE_API_URL` (por defecto `http://localhost:8000`); en la demostración la sirve la propia API. Pide el estado
  del trabajo cada 2 s, los cortes de la ROI como PNG y, en la vista 3D, la malla en JSON (con la forma y la afín
  del volumen) que dibuja con three.js dentro del volumen, junto a un corte axial. El asistente aparece como panel flotante en las pantallas con sesión y como página propia en `/asistente`.
- **Demostración:** el `Dockerfile` compila la interfaz (Node 24), instala el backend con `uv sync --locked`,
  descarga los pesos al construir y arranca `scripts/arrancar_demo.sh`: migraciones en SQLite y uvicorn en el
  puerto 7860, un solo proceso con la interfaz y la API en el mismo origen.
- **Scripts (`scripts/`) y entrenamiento (`entrenamiento/`):** clientes de línea de comandos. Los de datos
  trabajan sobre `datos/`; los de ROI, evaluación y rendimiento usan `build_pipeline`, la misma ruta que usa la
  aplicación web. `scripts/medir_rr01_api.py` mide RR-01 contra una API en marcha.
- **Informes (`reports/`):** salida en Markdown/CSV; solo cifras, nunca imágenes de pacientes.

```mermaid
flowchart LR
    U[Navegador<br/>React + Vite + three.js] -- /api con token Bearer --> A[API FastAPI<br/>prosta_ai.api]
    A --> DB[(PostgreSQL<br/>Alembic 0001, 0002)]
    A --> AS[Asistente CU06<br/>prosta_ai.assistant]
    AS -. opcional .-> OL[Ollama local]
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
    rutas[api/: salud, acceso, estudios, historial, trabajos, asistente] --> deps[api/deps.py<br/>sesion, usuario_actual]
    rutas --> adm[api/admision.py<br/>NIfTI, DICOM en .zip y cabecera limpia]
    adm --> dcm[pipeline/dicom.py<br/>leer_zip_dicom, dicom_a_nifti_limpio]
    rutas --> vol[api/volumenes.py<br/>CacheVolumenes, CacheMallas]
    vol --> mal[pipeline/malla.py<br/>malla_de_nifti]
    rutas --> asis[assistant/<br/>filtro, motor, contexto, proveedores]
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
    io -. DICOM .-> dcm[dicom.py<br/>leer_zip_dicom, imagen_a_volumen]
    malla[malla.py<br/>malla_de_nifti] -. lee mascara.nii.gz .-> base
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
