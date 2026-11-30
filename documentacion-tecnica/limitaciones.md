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

- **DICOM acotado.** Solo una serie axial en escala de grises por `.zip` (hasta 2000 archivos y 1 GiB
  descomprimido); un `.zip` con varias series, una serie no axial o cortes insuficientes se rechaza con 422. La
  máscara de referencia sigue siendo solo NIfTI. Al convertir se descartan todos los tags: el estudio queda como
  NIfTI y no conserva la fecha, el equipo ni ningún otro metadato del DICOM.
- **CPU y un trabajo a la vez.** El procesamiento corre en CPU, en un hilo del proceso de la API, de uno en uno:
  con varias personas procesando, los demás trabajos esperan en `pendiente`. Si la API se cierra a mitad de un
  trabajo, queda `fallido` al volver a arrancar y hay que pulsar «Procesar» otra vez.
- **Sin bloqueo de intentos de acceso.** `POST /api/acceso` no limita los intentos fallidos por alias ni por
  dirección; la cuenta es solo un alias académico y no se puede cambiar la contraseña.
- **Visor.** El comparador 2D muestra los dos paneles lado a lado («Original» y «Original + ROI») con zoom de
  100 % a 300 %, solo en cortes axiales. El visor 3D muestra la superficie de la máscara dentro del volumen con un
  único corte axial (no sagital ni coronal de la imagen); la superficie se suaviza solo para mostrarla y, si pasa
  de 60 000 triángulos, la máscara se submuestrea por bloques.
- **Asistente acotado.** El motor por reglas responde solo los temas de su base de conocimiento
  (`backend/prosta_ai/assistant/conocimiento.py`) y, si no reconoce la pregunta, lo dice. El proveedor Ollama es
  opcional, necesita un servidor local y no se usa en la demostración.
- **Demostración con disco efímero.** En la demostración publicada (Azure Container Apps) la base SQLite, las cuentas, los estudios y los
  resultados se pierden con cada reinicio o suspensión; la CPU gratuita es lenta y no hay copias de seguridad ni
  monitoreo (`docs/despliegue/demo_huggingface.md`). Solo para casos públicos de prueba.
- **Pruebas de la interfaz** solo manuales; no hay pruebas automatizadas del frontend.
- **RU-01 no realizada.** La prueba de usabilidad con personas no se hizo; queda como riesgo residual.

## Fuera de la versión entregada

| Elemento | Requisito | Estado |
|---|---|---|
| Prueba de usabilidad con personas | RU-01 | No realizada |
| Producción con alta disponibilidad, soporte y mantenimiento | Acta 3.1.2 (Won't) | Fuera del alcance; solo hay una demostración académica |

## Mejoras posibles

- Evaluar con más casos y con datos de otros centros; probar un posproceso que prefiera la componente más
  cercana al centro del campo de visión (caso prostate_07), elegido con el conjunto de validación.
- Cortes sagital y coronal de la imagen en el visor 2D y en el 3D.
- Límite de intentos de acceso y cambio de contraseña.
- Más de un trabajo a la vez (otro proceso de trabajo, que `SKIP LOCKED` ya permite en PostgreSQL) o GPU.
- Prueba de usabilidad RU-01 con usuarios de prueba.
