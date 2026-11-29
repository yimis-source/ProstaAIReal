# Código

## Pipeline (`backend/prosta_ai/pipeline/`)

| Módulo | Elementos principales | Lógica |
|---|---|---|
| `stages.py` | `CONTROL_CALIDAD`, `PREPARACION`, `SEGMENTACION`, `ROI`, `EVALUACION`, `STAGES` | Nombres de las etapas en su orden fijo. |
| `errors.py` | `StageError(stage: str, message: str)` | Error controlado con la etapa que falló. |
| `io.py` | `Volume(data, affine, spacing)`; `load_volume(files: list[Path], fmt: str) -> Volume`; `save_nifti(data, affine, path) -> None` | Lee un único NIfTI con nibabel; si es 4D usa el canal 0 (T2). Archivo dañado → `StageError`. `fmt="DICOM"` lee un único `.zip` con `dicom.leer_zip_dicom` (scripts; la aplicación ya guarda el NIfTI convertido). `save_nifti` borra `descrip`, `db_name` y `aux_file`. |
| `dicom.py` | `leer_zip_dicom(origen) -> sitk.Image`; `imagen_a_volumen(imagen)`; `dicom_a_nifti_limpio(imagen) -> bytes`; `DicomInvalido` | Extrae el `.zip` en una carpeta temporal que se borra siempre, con nombres propios (contra rutas `..` y absolutas), hasta 2000 archivos y 1 GiB descomprimido, y solo los archivos con la marca `DICM`. Exige una sola serie, 3D, un canal, ≥ 8 cortes de ≥ 32×32 y orientación axial; GDCM ordena los cortes por posición. Convierte LPS → RAS y escribe un `.nii.gz` en memoria con solo vóxeles y afín: ningún tag DICOM, campos de texto vacíos y gzip sin nombre ni fecha. Los errores son `StageError` de control de calidad con el mensaje para el usuario. |
| `malla.py` | `Malla(vertices, caras, espaciado, forma=None, afin=None).como_json()`; `malla_de_mascara(mascara, afin, max_triangulos=60000)`; `malla_de_nifti(ruta_mascara)` | Cada cara de vóxel que separa la máscara del fondo se vuelve dos triángulos; vértices en mm (RAS) con la afín del NIfTI. Si pasa de 60 000 triángulos submuestrea la máscara por bloques. Con `forma` y `afin`, `como_json()` agrega `volumen`: la forma (x, y, z) y la afín 4×4 del volumen completo sin submuestrear, para que el visor ubique los cortes junto a la malla. Sin dependencias nuevas. |
| `validators.py` | `Validator.set_next/handle/check`; `IntegrityValidator`; `MetadataValidator`; `detailed_validation(volume, reference=None)` | Cadena: 3D, valores finitos, intensidad no constante; luego ≥ 8 cortes (`MIN_SLICES`), cortes ≥ 32×32 (`MIN_SIDE`), espaciado positivo y referencia con la misma forma. |
| `progress.py` | `PipelineObserver` (Protocol); `PipelineProgress.attach/notify_start/notify_end/notify_failed`; `TimingRecorder.durations` | Reparte eventos de avance; `TimingRecorder` guarda segundos por etapa. |
| `preparation.py` | `PreparationConfig` (+ `from_json(path)`); `PreparedVolume`; `build_transforms(config) -> Compose`; `prepare_volume(volume, config) -> PreparedVolume` | Lee `preparacion.json` y aplica en MONAI `Orientationd` (RAS) → `Spacingd` (0,5 mm, bilineal) → `ScaleIntensityd` [0, 1] → `NormalizeIntensityd`. Guarda forma y afín originales para revertir. |
| `segmentation.py` | `SegmentationStrategy.segment(prepared) -> np.ndarray`; `PretrainedUNetStrategy(weights_dir, device=None)`; `NnUNetStrategy`; `create_strategy(name, weights_dir)`; `resolve_model_dir(name, weights_dir)` | Carga `UNet(**cfg.red)` una sola vez (`weights_only=True`, `.eval()`), infiere con `SlidingWindowInferer` (96³, lote 4, solape 0,5), hace `argmax`, conserva la mayor componente conexa de cada etiqueta (SimpleITK) y une las etiquetas 1 y 2. `NnUNetStrategy` solo informa que no está disponible. |
| `roi.py` | `mask_to_original_space(mask, prepared, original, stage=ROI) -> np.ndarray` | Para cada vóxel original calcula su índice en el espacio preparado con `inv(prepared.affine) @ original.affine` y toma el vecino más cercano, corte a corte. Resultado uint8 con la forma de la imagen original. |
| `evaluation.py` | `dice(pred, ref) -> float`; `iou(pred, ref) -> float`; `hd95(pred, ref, spacing=None)`; `distancia_media_superficie(pred, ref, spacing=None)` | Binariza (> 0); formas distintas → `ValueError`; ambas vacías → 1.0 en Dice/IoU y 0 en las distancias; solo una vacía → distancia infinita. Con `spacing`, las distancias salen en mm. |
| `base.py` | `PipelineInput(files, fmt, reference_files, output_dir)`; `PipelineOutput(image_path, mask_path, dice, iou, hd95, distancia_media_superficie, durations)`; `PipelineContext`; `BasePipeline.run(inp, progress)`; `Segmentation3DPipeline(strategy, config=None)` | `run` ejecuta las cinco etapas, notifica avance y convierte cualquier excepción no prevista en `StageError`. `build_roi` escribe `imagen.nii.gz` y `mascara.nii.gz` con la misma afín; `evaluate` solo calcula Dice, IoU, HD95 y distancia media de superficie si hay referencia. |
| `visualizacion.py` | `cargar_volumen(ruta_imagen, ruta_mascara=None)`; `corte_representativo(vol)`; `ImageSliceRenderer`, `MaskSliceRenderer`, `OverlaySliceRenderer`; `AvisoDecorator(renderer, aviso=AVISO_EXPERIMENTAL)`; `renderizador_exportacion()`; `guardar_imagen_roi(ruta_imagen, ruta_mascara, destino, indice=None) -> int` | Normaliza intensidad (percentiles 1–99), elige el corte axial con más ROI, superpone la ROI (#2dd4bf, alfa 0,45) y añade debajo una banda con el aviso (ancho mínimo 512 px). Todo lo exportado pasa por `AvisoDecorator`. |
| `factory.py` | `build_pipeline(model_name, model_dir) -> Segmentation3DPipeline`; `model_info(model_name, model_dir) -> dict` | Crea el pipeline con la estrategia; `model_info` devuelve nombre, versión, rutas y SHA-256 de los pesos para los informes. |

## Aplicación web (`backend/prosta_ai/`)

| Módulo | Elementos principales | Lógica |
|---|---|---|
| `config.py` | `Settings`, `get_settings()`, `BACKEND_DIR` | Lee las variables `PROSTA_*` del entorno o de `backend/.env`; `storage_dir` y `modelo_dir` relativas se resuelven desde `backend/`. |
| `constantes.py` | `AVISO_EXPERIMENTAL`; `PENDIENTE`, `EN_PROCESO`, `COMPLETADO`, `FALLIDO`, `NO_COMPATIBLE`; mensajes de error | Texto único del aviso y estados del trabajo. |
| `db.py` | `Base`, `ahora()`, `crear_motor(url)`, `crear_fabrica_sesiones(motor)` | Motor de SQLAlchemy 2.0; en SQLite activa las llaves foráneas. |
| `models.py` | `Usuario`, `Estudio`, `Archivo`, `Modelo`, `Trabajo`, `EtapaTrabajo`, `Resultado` | Tablas del modelo de datos (`docs/ejecucion/04_modelo_datos.md`). El esquema real lo crean las migraciones `0001_esquema_inicial.py` y `0002_resultado_rutas_salida.py` (`ruta_imagen` y `ruta_roi` en `resultado`). |
| `seguridad.py` | `hash_contrasena`, `verificar_contrasena`, `crear_token`, `leer_token`, `TokenNoValido` | bcrypt (12 rondas, primeros 72 bytes) y JWT HS256 firmado con `PROSTA_SECRET_KEY`, vigente `PROSTA_TOKEN_HORAS`. |
| `storage.py` | `AlmacenamientoPrivado(raiz)`: `guardar`, `guardar_salida`, `absoluta`, `carpeta_temporal`, `borrar_estudio`, `apartar_estudio`, `devolver_estudio`, `descartar`, `borrar_salidas`; `ArchivoGuardado(ruta, tamano_bytes, sha256)` | Escribe en `estudios/<EST-0001>/<rol>.<ext>` y `trabajo-<id>/`; roles `imagen`, `referencia`, `volumen`, `mascara`, `roi`. Nunca usa el nombre original. |
| `repositories/` | `RepositorioUsuarios`, `RepositorioEstudios`, `RepositorioArchivos`, `RepositorioModelos`, `RepositorioTrabajos`, `RepositorioResultados` | Consultas por tabla. `RepositorioTrabajos.siguiente_pendiente` usa `FOR UPDATE SKIP LOCKED` en PostgreSQL; `recuperar_interrumpidos` pasa a `fallido` los `en proceso`. |
| `processing/service.py` | `ProveedorPipeline(nombre, carpeta)` (+ `desde_ajustes`); `ObservadorEtapas`; `ServicioProcesamiento.procesar_siguiente/procesar/recuperar_interrumpidos` | Facade: construye el pipeline al primer trabajo, corre las 5 etapas, guarda las salidas y el `resultado`, o marca `fallido` con la etapa y un mensaje sin detalles internos. |
| `api/app.py` | `create_app(settings=None, *, motor=None, almacenamiento=None, proveedor_pipeline=None)` | Arranque con `--factory`; al iniciar recupera los interrumpidos y lanza la tarea si `PROSTA_WORKER_ACTIVO`; errores `{"detalle"}`, 422 con `campos`, 500 genérico. Con `PROSTA_FRONTEND_DIR` monta la interfaz en `/` (`_Interfaz`: una ruta de React sin extensión recibe `index.html`; `api/...` nunca). |
| `api/segundo_plano.py` | `TareaProcesamiento(servicio, intervalo_s)`: `iniciar`, `detener`, `activa` | Hilo del mismo proceso; si no hay pendientes espera `PROSTA_WORKER_INTERVALO_S`. |
| `api/deps.py` | `sesion`, `ajustes`, `almacenamiento`, `servicio`, `usuario_actual` | Dependencias de FastAPI; `usuario_actual` responde 401 sin token o con token alterado o vencido. |
| `api/admision.py` | `comprobar_imagen`, `comprobar_referencia`, `comprobar_nifti`, `comprobar_dicom`, `leer_limitado`, `limpiar_cabecera`, `a_bytes`, `ArchivoRechazado` | Imagen: `.nii`/`.nii.gz` con cabecera NIfTI real o un `.zip` DICOM, que convierte con `pipeline/dicom.py` (fuera del bucle de eventos); referencia: solo NIfTI. Límites RF-03 (en DICOM cuenta el `.zip` subido); borra `descrip`, `aux_file`, `intent_name` y `db_name` y las extensiones de la cabecera (RF-05). |
| `api/vistas.py`, `api/esquemas.py` | `detalle_estudio`, `detalle_trabajo`, `estado_visible`; `AliasEntrada`, `AccesoEntrada` | Cuerpos JSON del contrato (`docs/ejecucion/contrato_api.md`); el estado visible del estudio se calcula del último trabajo. |
| `api/volumenes.py` | `CacheVolumenes(maximo=4)`, `CacheMallas(maximo=4)` | Guardan en memoria el volumen y la máscara, y la malla ya en JSON, de los últimos 4 trabajos vistos; al eliminar un estudio se descartan sus trabajos. |
| `api/asistente.py` | `PreguntaEntrada`, `asistente(request)`, `preguntar` | `POST /api/asistente`: valida la pregunta (1 a 500 caracteres), carga el contexto del trabajo si viene `id_trabajo` (404 si no es del usuario) y responde con el `Asistente` de la aplicación. Solo lee. |
| `assistant/conocimiento.py` | `Tema`, `TEMAS` (23), `POR_ID`, `PANTALLAS`, `SUGERENCIAS_BASE` | Base de conocimiento fija: frases de cada tema, respuesta, temas relacionados y el tema de cada pantalla. |
| `assistant/filtro.py` | `es_clinica(texto)`, `normalizar(texto)`, `RESPUESTA_RECHAZO` | Filtro clínico (RF-22): palabras y frases de salud, diagnóstico o tratamiento sacan la pregunta del alcance; ante la duda rechaza. |
| `assistant/motor.py` | `MotorReglas.responder(pregunta, pantalla, contexto)`, `clasificar`, `responder` | Determinista y sin red: filtro clínico, preguntas sobre el trabajo abierto, «¿qué hago aquí?» según la pantalla y, si no, el tema con mayor puntaje (raíces, sinónimos e IDF, umbral 1,2); si ninguno llega, `no_entendido`. Devuelve `respuesta`, `tema`, `sugerencias`, `aviso` y `fuente`. |
| `assistant/contexto.py` | `ContextoTrabajo`, `cargar_contexto(db, usuario, id_trabajo, almacen)`, `responder_con_contexto` | Solo lo que la pantalla ya muestra (código, estado, etapas, error, Dice, IoU, cortes) y solo de trabajos del usuario; nunca vóxeles. |
| `assistant/proveedores.py` | `Asistente(llm=None)`, `ProveedorOllama(url, modelo, timeout_s)`, `crear_asistente(settings)` | Con `PROSTA_ASISTENTE_PROVEEDOR=ollama` la pregunta clínica nunca llega al modelo, la respuesta se vuelve a filtrar (si trae lenguaje clínico, rechazo fijo), se corta a 1500 caracteres y, si Ollama falla, responde el motor. |

Rutas, todas bajo `/api`:

| Ruta | Módulo | Caso de uso |
|---|---|---|
| `GET /salud` | `api/salud.py` | Estado y versión |
| `POST /acceso/verificar`, `POST /acceso` | `api/acceso.py` | CU01 |
| `POST /estudios` (NIfTI o DICOM en `.zip`), `GET /estudios/{id_estudio}` | `api/estudios.py` | CU02 |
| `POST /estudios/{id_estudio}/procesar`, `GET /trabajos/{id_trabajo}` | `api/estudios.py`, `api/trabajos.py` | CU03 |
| `GET /trabajos/{id_trabajo}/resultado`, `GET /trabajos/{id_trabajo}/corte/{indice}?capa=imagen\|mascara` | `api/trabajos.py` | CU04 |
| `GET /trabajos/{id_trabajo}/malla` | `api/trabajos.py` | CU04, visor 3D: `{"vertices", "caras", "espaciado", "unidades": "mm", "volumen": {"forma", "afin"}}`; `volumen` es la forma en vóxeles y la afín RAS (índice → mm) del volumen completo (contrato 4.14) |
| `GET /trabajos/{id_trabajo}/exportar` | `api/trabajos.py` | CU04: `.zip` con `mascara_roi.nii.gz`, `imagen_roi.png` (con aviso) y `resultado.json` |
| `GET /estudios` | `api/historial.py` | CU05 |
| `DELETE /estudios/{id_estudio}` | `api/estudios.py` | CU05: borra el estudio, sus trabajos y archivos (204; 409 si se está procesando) |
| `POST /asistente` | `api/asistente.py` | CU06 |

## Frontend (`frontend/src/`)

| Archivo | Función |
|---|---|
| `main.jsx`, `App.jsx` | Arranque, `AuthProvider` y rutas; `/cargar`, `/estudios/...` y `/asistente` pasan por `RutaProtegida`. |
| `api/cliente.js` | `pedir(ruta, opciones)` (exportada): token Bearer, errores `ErrorApi` con `detalle` y `campos`, cierre de sesión ante un 401 y cuerpo binario para los PNG. Funciones por ruta: `consultarSalud`, `verificarAlias`, `acceder`, `cargarEstudio`, `obtenerEstudio`, `procesarEstudio`, `obtenerTrabajo`, `obtenerResultado`, `obtenerCorte`, `obtenerMalla`, `eliminarEstudio`, `descargarResultado`. |
| `api/asistente.js` | `preguntarAsistente(pregunta, { pantalla, idTrabajo })` y `MAX_PREGUNTA` (500). |
| `api/historial.js`, `api/consultaPeriodica.js` | `listarEstudios()` con `pedir`; `consultarTrabajo(...)` cada 2 s (`INTERVALO_MS`) sin consultas solapadas. |
| `auth/AuthContext.jsx` | Sesión en `sessionStorage` (`prosta_token`, `prosta_alias`). |
| `pages/` | `Inicio` (CU00: accesos rápidos, últimos estudios con sesión y acceso al asistente), `Acceso` (CU01), `Cargar` (CU02, NIfTI o `.zip`), `Estado` (CU03), `Roi` (CU04, con «Vista 2D / Vista 3D» y «Descargar resultado»), `MisEstudios` (CU05, con «Eliminar»), `Asistente` (CU06, página con historial y sugerencias por tema), `NoEncontrada`. |
| `components/Visor.jsx` | Comparador de cortes con dos paneles sincronizados, «Original» y «Original + ROI» (dos capas PNG apiladas, `imagen` y `mascara`), con el mismo corte y el mismo zoom (100 % a 300 %): deslizador y botones de corte, interruptor «ROI» y opacidad (0,45 por defecto). Libera las URL de los PNG al cambiar de corte. |
| `components/Visor3D.jsx` | Carga perezosa; pide la malla (`obtenerMalla`) y la dibuja con three.js (`MeshPhongMaterial`, suavizada solo para mostrarla) dentro de la caja del volumen, con un plano que muestra el corte axial elegido (los PNG de `obtenerCorte`) ubicado con `volumen.afin`. Controles: corte, malla sólida o de alambre, vistas axial, sagital y coronal, restablecer y giro automático; OrbitControls para rotar y acercar. Libera geometría, texturas y renderizador al salir. |
| `components/Asistente.jsx`, `useAsistente.js`, `MensajeAsistente.jsx` | Panel flotante del asistente en las pantallas con sesión salvo `/asistente` (envía la pantalla y, en estado y ROI, el trabajo abierto); `useAsistente` es la lógica común con la página `/asistente`. |
| `components/PanelExplicativo.jsx` | Panel «¿Qué estoy viendo?» (RF-17) con Dice, IoU, modelo, tiempo y límites; textos de `docs/diseno/texto_roi.md`. |
| `components/` (resto) | `Layout` (barra lateral «Espacio de trabajo» con el logo y la navegación, barra superior con migas, panel del asistente y aviso fijo), `EncabezadoPagina` (título y migas), `Logo` (emblema en `assets/emblema.png` y el nombre), `Iconos`, `Aviso`, `EstadoApi` (consulta `/api/salud` 600 ms después de montar y se cancela al salir, D-062), `Etapas`, `EtiquetaEstado`, `Pasos`, `Mensaje`, `ErrorApi`, `RutaProtegida`. |
| `validacion.js`, `constantes.js` | Validación de la carga en el navegador (50/150 MB; imagen NIfTI o `.zip`, referencia NIfTI) y textos fijos (aviso, etapas, estados finales). |

## Scripts (`scripts/`)

| Script | Función |
|---|---|
| `descargar_datos.py` | Descarga y extrae (de forma segura) MSD Task05 en `datos/`; escribe `datos/FUENTE.md`. Opciones `--destino`, `--forzar`. |
| `inventario_datos.py` | Cuenta casos y calcula SHA-256 por archivo → `reports/datos/inventario_datos.{md,csv}`. |
| `verificar_anonimizacion.py` | Revisa texto libre de cabeceras NIfTI/MHD, nombres y ausencia de DICOM → `reports/datos/`. |
| `analizar_geometria.py` | Forma, espaciado, orientación, volumen y etiquetas por caso → `reports/datos/geometria*.{md,csv}`. |
| `control_calidad.py` | Reglas RF-10 (gzip completo, finito, ≥ 8 cortes, ≥ 32×32, etiquetas {0,1,2}); excluye y registra motivo. |
| `convertir_nifti.py` | MSD 4D → NIfTI 3D (canal T2); PROMISE12 MHD → NIfTI; salida en `datos/convertidos/`. |
| `verificar_fuga.py` | Verifica la división (intersecciones y huella) y busca estudios idénticos entre MSD y PROMISE12. |
| `preprocesar.py` | Preparación independiente (RAS, 0,5 mm, escala, normalización) de un volumen: `ENTRADA SALIDA [--espaciado] [--sin-normalizar]`. |
| `descargar_modelo.py` | Descarga el bundle `prostate_mri_anatomy` de Hugging Face (revisión fijada) y genera `preparacion.json` desde `configs/inference.json` con `construir_preparacion(inference, version)`. |
| `generar_roi.py` | Ejecuta el pipeline sobre `--caso` o `--imagen [--referencia]` y guarda imagen, máscara y PNG con aviso. |
| `medir_rendimiento.py` | Tiempo por paso y pico de RSS con `medir(caso, datos, modelos, repeticiones, dispositivo)`; en GPU también el nombre de la GPU y su memoria pico (`torch.cuda.max_memory_allocated`). |
| `verificar_roi.py` | Comprueba forma/afín, binariedad, cabeceras limpias y Dice recalculado desde la máscara guardada. |
| `analizar_errores.py` | VP/FP/FN, componentes conexas y cobertura de cortes por caso (`--casos` o `--peores CSV --n N`). |
| `medir_rr01_api.py` | RR-01 contra una API en marcha (`--url`, `--imagenes`, `--etiquetas`): crea una cuenta de prueba, carga y procesa los 5 casos de prueba y escribe `reports/rendimiento/rr01_api_<fecha>.md`. |
| `arrancar_demo.sh` | Demostración: exige `PROSTA_SECRET_KEY` (≥ 32 caracteres, no la de desarrollo), fija SQLite y almacenamiento en `PROSTA_DEMO_DATOS`, aplica `alembic upgrade head` y arranca uvicorn en `0.0.0.0:${PROSTA_DEMO_PUERTO:-7860}` con `PROSTA_FRONTEND_DIR`. Lo usa el `Dockerfile`. |
| `postgres_local.sh` | `iniciar`, `estado`, `detener` de un clúster PostgreSQL propio en `.pgdata/` (ver [Instalación](instalacion.md)). |

## Entrenamiento (`entrenamiento/`)

- **`division.py`**: `SEMILLA = 2026`, `PROPORCIONES` 70/15/15. `dividir(casos, semilla=SEMILLA)` mezcla los
  casos ordenados con la semilla; `verificar_division(conjuntos, esperados=None)` exige conjuntos disjuntos y
  completos; `huella(conjuntos)` calcula el SHA-256; `cargar_division(ruta)` lee y verifica
  `division_task05.json`; `crear_division(datos, salida, semilla)` lo regenera.
- **`evaluar.py`**: `evaluar_casos(modelo, carpeta, datos, ids, dispositivo)` ejecuta `build_pipeline` por caso
  en una carpeta temporal y devuelve Dice, IoU y tiempo; `construir_informe(...)` escribe el Markdown con
  condiciones, tabla, veredicto frente a `META_DICE = 0.80` (RF-24) y limitaciones.
- **`entrenar.py`**: ajuste fino (o `--desde-cero`) con la misma `PreparationConfig` de la inferencia.
  `preparar_etiqueta(ruta, cfg)` intercambia las etiquetas de Task05 (1 = periférica, 2 = transición) a las del
  modelo base; `crear_red(cfg, pesos_base, dispositivo)`, `validar(...)` (Dice de validación) y
  `escribir_salida(...)` deja `modelos/<nombre>/` con pesos, `preparacion.json`, `metadatos.json`,
  `division.json`, `historial.json` y `FICHA.md`. `--prueba-rapida` hace una comprobación en CPU.
