# Limitaciones y mejoras

## Limitaciones del modelo y la evaluación

- **Pocos casos de prueba.** La métrica oficial sale de 5 casos (Dice 0,8925 ± 0,0340); un caso malo mueve mucho
  la media.
- **Cambio de dominio.** El modelo se entrenó con Prostate158 (T2, 3 T, otro hospital); Task05 tiene cortes de
  3,6–4 mm y otro protocolo. El remuestreo a 0,5 mm interpola y no añade detalle. Tampoco puede descartarse
  que el preentrenamiento haya visto datos parecidos a Task05 (posible sobreestimación).
- **Caso prostate_07.** Dice 0,2255 (conjunto de entrenamiento): el modelo predice una región falsa de 24 225
  vóxeles fuera de la glándula que el posproceso de mayor componente conserva. No afecta al Dice de prueba.
- **Errores en base y ápex.** prostate_10 y prostate_46 sobresegmentan; prostate_28 (prueba, 11 cortes de
  4 mm) subsegmenta. Diferencias de criterio de anotación entre conjuntos.
- **Métricas.** El pipeline calcula Dice, IoU, HD95 y distancia media de superficie; la aplicación web guarda y
  muestra solo Dice e IoU. No hay estudio de variabilidad entre observadores.
- **Ajuste fino no adoptado.** En el ciclo 5 (tarea 1603) se ajustó el modelo en Colab con los 22 casos de
  entrenamiento; obtuvo un Dice medio de 0,8735 frente a 0,8925 del preentrenado en los mismos 5 casos de prueba,
  así que se conserva el preentrenado. `NnUNetStrategy` es un marcador sin implementación.
- **Rendimiento.** RR-01 se midió por la API con los 5 casos de prueba en un solo equipo (CPU Ryzen 5 5600G):
  máximo 17,5 s de procesamiento y 24,0 s de punta a punta. En GPU (Tesla T4 de Colab) solo se midió el pipeline
  con un estudio, no la aplicación.
- **Uso no clínico.** Sin validación clínica ni externa; los resultados no son diagnósticos.

## Límites de la aplicación web

- **Solo NIfTI.** DICOM y `.zip` no entraron en la versión entregada: la API los rechaza con 422 y
  `load_volume(..., "DICOM")` falla con un mensaje controlado.
- **Visor 2D.** Un solo panel con la ROI que se puede ocultar, deslizador de corte y opacidad. No hay visor 3D,
  ni zoom, ni los dos paneles lado a lado de `docs/diseno/visor_roi.md`. El PNG de la ROI con aviso (`roi.png`)
  se guarda en el almacenamiento privado, pero no hay ruta para descargarlo.
- **Sin borrar estudios** ni cambiar la contraseña; la cuenta es solo un alias académico.
- **Procesamiento de uno en uno** en un hilo del proceso de la API: si la API se cierra a mitad de un trabajo,
  queda `fallido` al volver a arrancar y hay que pulsar «Procesar» otra vez.
- **Proxy de Vite fijo.** `frontend/vite.config.js` envía `/api` a `http://localhost:8000`: para usar la interfaz
  en desarrollo la API debe ir en el puerto 8000, o hay que cambiar esa línea.
- **Entorno no bloqueado.** Solo las dependencias directas están fijadas en `backend/pyproject.toml`; sin
  `uv.lock` ni `.python-version` versionados, las transitivas se resuelven al instalar. Además, `uv sync` no
  instala el paquete `prosta_ai` (ver [Instalación](instalacion.md)).
- **Pruebas de la interfaz** solo manuales; no hay pruebas automatizadas del frontend.
- **RU-01 no realizada.** La prueba de usabilidad con personas no se hizo; queda como riesgo residual.

## Fuera de la versión entregada

| Elemento | Requisito | Estado |
|---|---|---|
| Asistente (CU06) | RF-20 a RF-22 | No implementado |
| Visor 3D | Diseño del visor | No implementado |
| Carga de DICOM y `.zip`, desidentificación DICOM | RF-02, RF-03 | No implementado |
| Prueba de usabilidad con personas | RU-01 | No realizada |
| Exportar o descargar la imagen de la ROI desde la interfaz | Contrato de la API, sección 5 | No implementado |

## Mejoras posibles

- Evaluar con más casos y con datos de otros centros; probar un posproceso que prefiera la componente más
  cercana al centro del campo de visión (caso prostate_07), elegido con el conjunto de validación.
- Lectura y desidentificación de DICOM, visor con zoom y vista lado a lado, descarga del PNG con aviso.
- Fijar el entorno (`uv.lock`, `[build-system]`) y hacer configurable el destino del proxy de Vite.
- Prueba de usabilidad RU-01 con usuarios de prueba.
