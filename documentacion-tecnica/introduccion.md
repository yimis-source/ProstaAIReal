# Introducción

## Propósito

Construir y documentar, con fines académicos, una ruta reproducible de segmentación 3D de la próstata en MRI
(secuencia T2) usando datos públicos y anónimos, medir su calidad técnica con Dice e IoU y ofrecerla en una
aplicación web sencilla: cargar un estudio NIfTI, procesarlo, ver la ROI sobre los cortes y consultar los
estudios anteriores. Uso académico, no diagnóstico.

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
  integración con PostgreSQL y RR-01 medido por la API (`reports/rendimiento/rr01_api_2026-11-27.md`).

Fuera de la versión entregada: CU06 (asistente), visor 3D, carga de DICOM y `.zip`, y la prueba de usabilidad
con personas (RU-01). Ver [Limitaciones](limitaciones.md).
