# Introducción

## Propósito

Construir y documentar, con fines académicos, una ruta reproducible de segmentación 3D de la próstata en MRI
(secuencia T2) usando datos públicos y anónimos, medir su calidad técnica con Dice e IoU y ofrecerla en una
aplicación web sencilla: cargar un estudio NIfTI o DICOM, procesarlo, ver la ROI sobre los cortes o en 3D,
descargar el resultado y consultar los estudios anteriores, con un asistente que orienta sobre el uso. Uso
académico, no diagnóstico.

## Alcance de la versión entregada

**Pipeline y evaluación (ciclos 1 a 5):**

- **Datos:** descarga de MSD Task05_Prostate (CC BY-SA 4.0), inventario con SHA-256, verificación de
  anonimización, análisis de geometría, control de calidad (RF-10), conversión a NIfTI 3D y verificación de fuga
  de pacientes (`scripts/`).
- **División por paciente** 22/5/5 con semilla 2026 (`entrenamiento/division_task05.json`).
- **Pipeline** en el paquete `prosta_ai` (`backend/prosta_ai/pipeline/`): cinco etapas (control de calidad,
  preparación, segmentación con la U-Net 3D preentrenada `prostate_mri_anatomy`, ROI en la rejilla original y
  evaluación).
- **Imagen de la ROI** (PNG) con el aviso experimental impreso (`pipeline/visualizacion.py`).
- **Evaluación:** Dice 0,8925 ± 0,0340 e IoU 0,8071 ± 0,0534 en los 5 casos de prueba
  (`reports/evaluacion/informe_metricas_ciclo5.md`), con tiempo y memoria medidos en CPU y GPU, verificación de
  la ROI y análisis de errores (`reports/`).
- **Ajuste fino** ejecutado en Colab en el ciclo 5 (tarea 1603): Dice 0,8735 en los mismos 5 casos, por debajo
  del preentrenado, así que no se adoptó.

**Aplicación web (ciclo 6):**

- **API FastAPI** (`backend/prosta_ai/api/`): acceso con alias y contraseña y token firmado (CU01), carga de
  estudios NIfTI con validación y limpieza de cabecera (CU02), «Procesar» y estado del trabajo por etapas (CU03),
  resultado y cortes en PNG para el visor (CU04) e historial (CU05).
- **Procesamiento en segundo plano** en el mismo proceso de la API: un hilo toma los trabajos pendientes de uno
  en uno y corre el mismo pipeline (`backend/prosta_ai/processing/`).
- **PostgreSQL** con SQLAlchemy y migraciones Alembic `0001` y `0002`; los archivos quedan en un almacenamiento
  privado en disco y la base solo guarda rutas y huellas.
- **Interfaz React con Vite** (`frontend/`): pantallas de inicio, acceso, carga, estado, ROI con el panel
  «¿Qué estoy viendo?» y «Mis estudios», con el aviso de uso no diagnóstico en todas.
- **Pruebas:** unitarias (pipeline, scripts, entrenamiento, almacenamiento, base y API con SQLite), de
  integración con PostgreSQL y RR-01 medido por la API (`reports/rendimiento/rr01_api_2026-11-27.md`). En el
  ciclo 7 se suma una prueba de carga con Locust (`tests/carga/`).

**Ampliación del ciclo 7 (28/11, noche; RD-36):**

- **DICOM en `.zip` (RF-02, RF-03):** la imagen del estudio puede ser una serie DICOM axial en un único `.zip`
  (la máscara de referencia sigue siendo NIfTI). La API la convierte en memoria a un NIfTI con solo la geometría
  y los vóxeles (`backend/prosta_ai/pipeline/dicom.py`); no se guarda ningún tag ni metadato del DICOM.
- **Asistente de orientación CU06 (RF-20 a RF-22):** `POST /api/asistente` responde dudas sobre el uso de la
  aplicación con un motor por reglas sin red (`backend/prosta_ai/assistant/`), con un filtro clínico que rechaza
  las preguntas de salud. Opcionalmente redacta con un modelo local de Ollama, detrás de los mismos filtros. En la
  interfaz hay un panel flotante en todas las pantallas con sesión y una página propia (`/asistente`).
- **Visor 3D:** en la pantalla de la ROI, «Vista 3D» dibuja con three.js la superficie de la máscara que entrega
  `GET /api/trabajos/{id}/malla`, ubicada dentro del volumen de la imagen con un corte axial navegable (29/11,
  RD-43).
- **Interfaz igual a las pantallas originales (29/11, RD-43):** barra lateral «Espacio de trabajo» con el logo de
  Prosta-AI, comparador de la ROI con dos paneles sincronizados, procesamiento con barra de avance, «Mis estudios»
  con cifras y filtros, fuente Inter y animaciones breves.
- **Paridad con la versión base del equipo:** eliminar estudios desde «Mis estudios»
  (`DELETE /api/estudios/{id}`), descargar el resultado en `.zip` (`GET /api/trabajos/{id}/exportar`), inicio
  con accesos rápidos y últimos estudios, y la página del asistente.
- **Demostración:** un solo contenedor (`Dockerfile`) con la interfaz compilada servida por la propia API,
  SQLite y los pesos descargados al construir; arranque con `scripts/arrancar_demo.sh` (guía en
  `docs/despliegue/demo_huggingface.md`).
- **Entorno bloqueado:** `backend/uv.lock` versionado y `[build-system]` en `backend/pyproject.toml`, así que
  `uv sync --extra dev` instala las versiones exactas y el paquete `prosta_ai`.

Fuera de la versión entregada: la prueba de usabilidad con personas (RU-01). Ver [Limitaciones](limitaciones.md).
