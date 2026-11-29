# Flujo de procesamiento

El mismo pipeline sirve a la aplicación web y a los scripts. Entrada: un estudio NIfTI (3D, o 4D del que se
toma el canal 0 = T2) y, opcionalmente, una máscara de referencia NIfTI. Salida: `imagen.nii.gz`,
`mascara.nii.gz` (misma forma y afín), un PNG con el aviso y, si hay referencia, Dice e IoU. Lo orquesta
`BasePipeline.run` (`backend/prosta_ai/pipeline/base.py`). Uso académico, no diagnóstico.

## En la aplicación web (CU01 a CU05)

1. **Acceso (CU01).** La pantalla `/acceso` pregunta si el alias existe (`POST /api/acceso/verificar`). Si no
   existe, crea la cuenta con contraseña y confirmación; si existe, pide la contraseña (`POST /api/acceso`). La
   API devuelve un token firmado que el navegador guarda en `sessionStorage` y envía como `Bearer`.
2. **Carga (CU02).** En `/cargar` se elige la imagen NIfTI y, opcionalmente, la máscara de referencia. El
   navegador revisa extensión y tamaño (50 MB por archivo, 150 MB por estudio) y la API lo vuelve a revisar
   todo (`api/admision.py`): extensión y cabecera NIfTI, gzip completo, volumen legible. Si se admite, limpia los
   campos de texto libre de la cabecera (RF-05), guarda los archivos en el almacenamiento privado con el código
   `EST-0001` y registra el estudio y sus archivos (ruta, tamaño, SHA-256). Si se rechaza, responde 422 y no
   queda nada guardado.
3. **Procesar (CU03).** En `/estudios/:id/estado` el botón «Procesar» llama a
   `POST /api/estudios/{id}/procesar`: se crea un trabajo `pendiente` con sus 5 etapas y la respuesta llega de
   inmediato. La tarea en segundo plano lo toma, lo marca `en proceso`, arma la entrada con las rutas del
   almacenamiento y corre el pipeline. `ObservadorEtapas` deja en la base el inicio, el fin y la duración de cada
   etapa. Al terminar guarda `volumen.nii.gz`, `mascara.nii.gz` y `roi.png` en `trabajo-<id>/`, crea la fila de
   `resultado` (Dice, IoU, tiempo) y marca el trabajo `completado`. Si una etapa falla, el trabajo queda
   `fallido` con `etapa_fallida` y `mensaje_error`, y se borran sus salidas; si falla el control de calidad, el
   estudio queda `no compatible`. La pantalla consulta `GET /api/trabajos/{id}` cada 2 s hasta un estado final.
4. **Ver la ROI (CU04).** En `/estudios/:id/roi` la interfaz toma el último trabajo `completado` del estudio y
   pide `GET /api/trabajos/{id}/resultado` (Dice, IoU, modelo, tiempo, número de cortes y aviso). El visor pide
   cada corte como dos PNG del mismo tamaño, `capa=imagen` en gris y `capa=mascara` con la ROI sobre fondo
   transparente, y los apila; el deslizador cambia de corte, el interruptor muestra u oculta la ROI y otro
   deslizador cambia su opacidad. La API lee el volumen una vez y lo guarda en un caché de los últimos 4
   trabajos. Al lado, el panel «¿Qué estoy viendo?» explica la ROI, Dice e IoU y los límites del modelo.
5. **Historial (CU05).** `/estudios` lista con `GET /api/estudios` los estudios del usuario, del más reciente al
   más antiguo, con su estado y las métricas del último trabajo.

```mermaid
sequenceDiagram
    actor U as Usuario
    participant W as Interfaz React
    participant A as API FastAPI
    participant DB as PostgreSQL
    participant T as Tarea en segundo plano
    participant P as Pipeline
    U->>W: carga imagen (y referencia)
    W->>A: POST /api/estudios
    A->>A: admisión NIfTI y cabecera limpia
    A->>DB: estudio + archivos (ruta, SHA-256)
    A-->>W: 201 EST-0001, listo para procesar
    U->>W: Procesar
    W->>A: POST /api/estudios/1/procesar
    A->>DB: trabajo pendiente + 5 etapas
    A-->>W: 201 trabajo pendiente
    T->>DB: toma el pendiente (SKIP LOCKED), en proceso
    T->>P: run(PipelineInput, ObservadorEtapas)
    P-->>DB: inicio y fin de cada etapa
    T->>DB: resultado (Dice, IoU, rutas), completado
    loop cada 2 s
        W->>A: GET /api/trabajos/1
        A-->>W: estado y etapas
    end
    W->>A: GET /api/trabajos/1/resultado y /corte/{i}?capa=...
    A-->>W: métricas, aviso y PNG de los cortes
```

## Etapas del pipeline

1. **Control de calidad.** `load_volume` lee el NIfTI (`io.py`); `detailed_validation` aplica
   `IntegrityValidator` y `MetadataValidator` (`validators.py`). La referencia se binariza (> 0).
2. **Preparación.** `prepare_volume` aplica las transformaciones de `preparacion.json`: orientación RAS,
   remuestreo a 0,5 mm, escala [0, 1] y normalización (`preparation.py`).
3. **Segmentación.** `PretrainedUNetStrategy.segment` infiere por ventana deslizante 96³, toma `argmax`,
   conserva la mayor componente de cada etiqueta y une las etiquetas 1 y 2 en una máscara binaria
   (`segmentation.py`).
4. **ROI.** `mask_to_original_space` devuelve la máscara a la rejilla original por vecino más cercano; se
   guardan `imagen.nii.gz` y `mascara.nii.gz` sin texto libre en la cabecera (`roi.py`, `io.save_nifti`).
5. **Evaluación.** Si hay referencia, `dice`, `iou`, `hd95` y `distancia_media_superficie` se calculan en la
   rejilla original (`evaluation.py`). La aplicación web guarda y muestra solo Dice e IoU.
6. **Imagen con aviso** (fuera del pipeline, en `scripts/generar_roi.py` y en `ServicioProcesamiento`):
   `guardar_imagen_roi` dibuja el corte axial con más ROI, la superposición y la banda con
   `AVISO_EXPERIMENTAL` (`visualizacion.py`). En la aplicación se guarda como `roi.png` del trabajo.

Cualquier fallo se convierte en `StageError(etapa, mensaje)` y se notifica a los observadores con
`notify_failed`; `TimingRecorder` guarda la duración de cada etapa terminada.

## Por línea de comandos

```mermaid
sequenceDiagram
    actor U as Usuario (CLI)
    participant G as scripts/generar_roi.py
    participant F as factory.build_pipeline
    participant P as Segmentation3DPipeline
    participant S as PretrainedUNetStrategy
    participant V as visualizacion
    U->>G: --caso prostate_13
    G->>F: build_pipeline("prostate_mri_anatomy", modelos/...)
    F-->>G: pipeline (estrategia U-Net)
    G->>P: run(PipelineInput, PipelineProgress)
    P->>P: control de calidad (load_volume + detailed_validation)
    P->>P: preparación (prepare_volume: RAS, 0,5 mm, intensidad)
    P->>S: segment(prepared)
    S-->>P: máscara binaria (espacio preparado)
    P->>P: ROI (mask_to_original_space + save_nifti)
    P->>P: evaluación (dice, iou, hd95 si hay referencia)
    P-->>G: PipelineOutput(image_path, mask_path, dice, iou, hd95, durations)
    G->>V: guardar_imagen_roi(imagen, máscara, roi_prostate_13.png)
    V-->>G: índice del corte usado
    G-->>U: rutas, Dice/IoU y tiempos por etapa
```
