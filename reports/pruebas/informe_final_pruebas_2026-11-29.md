# Informe final de pruebas · Prosta-AI · 29/11/2026

Tarea 1819 del ciclo 7 ampliado (RD-36). Responsable: Fernando José Angulo Núñez (Tester, Gerente de planeación).
Uso académico y experimental: los resultados de Prosta-AI no son un diagnóstico. Todas las pruebas usaron datos
públicos y anónimos (MSD Task05, Prostate158, PROMISE12) o archivos sintéticos, y cuentas con alias de prueba.

| Dato | Valor |
|---|---|
| Versión final probada | `c51cfc6`, integración local de `desarrollo` con las ramas de los cinco integrantes, con la corrección de D-REN-01 (`64cac1c`); API `0.7.0` |
| Versiones intermedias de la fase B | `e93c02b` (código congelado el 29/11 a las 03:45; seguridad y compatibilidad) y `fc70c4d` (con las correcciones de la 1818 menos D-REN-01; humo, rendimiento, carga, estrés y primera regresión) |
| Equipo de la fase B | AMD Ryzen 5 5600G (12 hilos), 30,7 GB de RAM, sin GPU; Arch Linux, núcleo 7.3.6 |
| Fase A | Ciclos 1 a 7 hasta el cierre documental del 28/11: pruebas unitarias, de integración, verificaciones de datos y del modelo, RR-01 y RA-01 |
| Fase B | Noche del 28/11 y madrugada del 29/11, sobre la versión final: humo, regresión, seguridad, compatibilidad, rendimiento, carga, estrés, usabilidad y aceptación |

**Sobre el Plan de Pruebas v1.0.** El documento del Plan de Pruebas v1.0 no está en el repositorio. Los casos de este
informe (CP-REG, CP-SEG, CP-COM, CP-REN, CP-CAR, CP-EST) se toman tal como aparecen en los informes de cada prueba,
con el criterio que cada informe cita del plan. No podemos comprobar desde el repositorio si el plan tenía casos que
ningún informe menciona (por ejemplo, CP-REG-02 o CP-SEG-01 a CP-SEG-05 y CP-SEG-07 no aparecen en los informes de la
fase B). Los casos de aceptación (CP-ACE) se definen en `aceptacion_2026-11-29.md`, a partir de los criterios del
Acta.

## 1. Resumen

| Tipo de prueba | Casos | Pasan | Pasan con observaciones o en parte | No pasan | No ejecutados o pendientes |
|---|---:|---:|---:|---:|---:|
| Fase A (unitarias, integración, datos, modelo, RR-01, RA-01) | 10 | 9 | 1 (RA-01) | 0 | 0 |
| Humo y regresión (CP-REG) | 4 | 4 | 0 | 0 | 0 |
| Seguridad (CP-SEG y aislamiento) | 6 | 3 | 2 | 1 (CP-SEG-10) | 0 |
| Compatibilidad (CP-COM) | 4 | 0 | 2 (CP-COM-01, CP-COM-04) | 0 | 2 (CP-COM-02, CP-COM-03) |
| Rendimiento (CP-REN) | 2 | 2 | 0 | 0 | 0 |
| Carga (CP-CAR) | 3 | 2 (tras corregir D-REN-01) | 1 (CP-CAR-03) | 0 | 0 |
| Estrés (CP-EST) | 4 | 3 | 1 (CP-EST-03) | 0 | 0 |
| Usabilidad (RU-01) | 1 | 0 | 0 | 0 | 1 (sesiones pendientes) |
| Aceptación (CP-ACE) | 1 | 0 | 0 | 0 | 1 (revisión con el Propietario pendiente) |
| **Total** | **35** | **23** | **7** | **1** | **4** |

- La versión final `c51cfc6` pasa la regresión completa: 405 de 405 pruebas automáticas con PostgreSQL y el modelo
  real, Dice medio 0,8925 en los 5 casos de prueba y el recorrido CU01 a CU06 en 26 s con el aviso no diagnóstico a la
  vista.
- La fase B encontró 14 defectos, ninguno alto ni crítico: 5 de severidad media y 9 baja. Se corrigieron 6 y 8 quedan
  como riesgo residual.
- Faltan cosas que no se pudieron hacer en esta noche ni en este equipo y quedan a cargo del equipo: las sesiones de
  RU-01 con personas, la revisión de aceptación con el docente, Edge, Windows 11 con WSL2, WebKit y PostgreSQL 16
  (sección 6).

## 2. Fase A: casos de los ciclos anteriores

| Caso | Qué se probó | Ciclo y tarea | Resultado | Evidencia |
|---|---|---|---|---|
| Anonimización de los datos | Cabeceras y nombres de los NIfTI y MetaImage descargados | Ciclo 1 | **Pasa**: sin hallazgos en 1084 archivos de los cuatro conjuntos | `reports/datos/verificacion_anonimizacion.md` |
| Control de calidad (RF-10) | Lectura, dimensiones, valores e intensidad de imágenes y máscaras | Ciclos 2 y 3 | **Pasa**: 128 de 128 casos aprobados | `reports/calidad/control_calidad.md` |
| División por paciente | Sin fuga entre entrenamiento, validación y prueba | Ciclo 3 | **Pasa**: sin pacientes repetidos entre conjuntos de Task05 (los duplicados con PROMISE12 quedan documentados) | `reports/division/verificacion_division.md` |
| Pruebas unitarias del pipeline y del entrenamiento | Validadores, preparación, segmentación, ROI, evaluación, entrenamiento | Ciclos 2 a 5 | **Pasan** en todos los cierres; al congelar el ciclo 6, 229 pasan y 12 se omiten sin PostgreSQL | `backend/tests/pipeline/`, `backend/tests/entrenamiento/`, `tests/`; `docs/gestion/tsp/ciclo6_postmortem.md` |
| Verificación de la ROI | Forma, afín, binaria, cabecera sin texto y Dice coincidente en los 5 casos de prueba | Ciclo 4 (11/11) | **Pasa**: todas las comprobaciones en los 5 casos | `reports/roi/verificacion_roi_2026-11-11.md` |
| Evaluación del modelo (RF-24) | Dice e IoU en el conjunto de prueba, meta Dice ≥ 0,80 | Ciclo 5 (1605) | **Pasa**: Dice medio 0,8925 ± 0,0340 | `reports/evaluacion/informe_metricas_ciclo5.md` |
| Rendimiento de la inferencia (1408) | Tiempo y memoria del pipeline sin la web, CPU y GPU | Ciclos 4 y 5 | **Pasa**: RR-01 con 104 s de margen en CPU y 113 s en GPU | `reports/rendimiento/rendimiento_1408_2026-11-07.md`, `rendimiento_1408_gpu_2026-11-13.md` |
| Pruebas de API y de integración con PostgreSQL | Carga, admisión, procesamiento, cola y migraciones contra PostgreSQL | Ciclo 6 (1705 a 1711; integración en la 1708) | **Pasan**: 9 pruebas de integración en verde en el punto de decisión del 26/11; en RA-01, 31 de base e integración | `backend/tests/api/`, `backend/tests/integracion/`, `backend/tests/db/` |
| RR-01 por la API | Procesar un estudio en ≤ 120 s por la API web, 5 casos de prueba | Ciclo 6 (1715, 27/11) | **Pasa**: media 15,2 s, máximo 17,5 s | `reports/rendimiento/rr01_api_2026-11-27.md` |
| RA-01 | Instalar y ejecutar desde un clon limpio siguiendo solo la documentación | Ciclo 7 (1807, 27/11) | **Pasa con observaciones**: 241 pruebas en verde y `prostate_34` con Dice 0,910 por la API; 10 desviaciones de la documentación, 7 corregidas en el ciclo | `reports/reproducibilidad/ra01_2026-11-27.md` |

## 3. Fase B: casos sobre la versión final

### 3.1 Humo y regresión (1810 y 1818)

| Caso | Criterio | Versión | Resultado | Evidencia |
|---|---|---|---|---|
| CP-REG-05 | `npm ci && npm run build` sin errores | `fc70c4d` y `c51cfc6` | **Pasa**: 66 paquetes, 74 módulos, 1,4 s | `reports/pruebas/humo_2026-11-29.md`, `regresion_2026-11-29.md` |
| CP-REG-04 | Recorrido CU01 a CU06 con el modelo real en < 5 min, aviso visible | `e93c02b`, `fc70c4d` y `c51cfc6` | **Pasa**: 16 de 16 pasos en 26 s (1366×768 y 1280×720); la primera corrida dejó H1 y H2, corregidos | `humo_2026-11-29.md`, `regresion_2026-11-29.md`, `capturas/humo_roi_chromium_1366x768_2026-11-29.png` |
| CP-REG-01 | Suite completa con PostgreSQL y el modelo real, sin fallos | `fc70c4d` y `c51cfc6` | **Pasa**: 404 de 404 y, con la prueba nueva de D-REN-01, 405 de 405 | `regresion_2026-11-29.md` |
| CP-REG-03 | Dice medio de los 5 casos de prueba = 0,8925 ± 0,005 | `fc70c4d` | **Pasa**: 0,8925 (no se repitió en `c51cfc6`, que no toca el pipeline) | `regresion_2026-11-29.md`, `regresion_2026-11-29_evaluacion_prueba.csv` |

Versiones exactas del ambiente: `reports/pruebas/versiones_2026-11-29.txt`.

### 3.2 Seguridad (1812, Juan)

| Caso | Resultado | Defectos |
|---|---|---|
| CP-SEG-06 · Nombres de archivo maliciosos y zip slip | **Aprobado**: los nombres no llegan ni al disco ni a la base; zip slip rechazado en sus tres variantes; el NIfTI convertido desde DICOM no guarda nombre ni ID de paciente | — |
| CP-SEG-08 · OWASP ZAP (pasivo) y cabeceras | **Aprobado con observaciones** | D-SEG-02, D-SEG-03, D-SEG-05 |
| CP-SEG-09 · Dependencias (pip-audit, npm audit) | **Aprobado con observaciones**: se aceptan con justificación, salvo starlette y python-multipart | D-SEG-04 |
| CP-SEG-10 · 20 ingresos fallidos seguidos | **No aprobado**: sin bloqueo ni retardo | D-SEG-01, D-SEG-06 |
| CP-SEG-11 · La demo exige una `PROSTA_SECRET_KEY` propia | **Aprobado** | — |
| Aislamiento entre usuarios en lo nuevo (asistente, exportar, malla, eliminar) | **Aprobado**: lo ajeno da 404 igual que lo inexistente | — |

Evidencia: `reports/seguridad/seguridad_2026-11-29.md` y sus anexos (rama `analista/juan-riascos`). Se probó sobre
`e93c02b`; la corrección de D-REN-01 cambió después `backend/prosta_ai/api/estudios.py` y la seguridad no se repitió
sobre `c51cfc6` (las pruebas automáticas de nombres de archivo y aislamiento sí corrieron en la regresión).

### 3.3 Compatibilidad (1813, Sergio)

| Caso | Resultado | Defectos o desviaciones |
|---|---|---|
| CP-COM-01 · Chromium, Firefox y WebKit a 1280×720, 1366×768 y 1920×1080 | **Pasa con observaciones** en Chromium y Firefox (6 de 6 combinaciones completan el recorrido). **WebKit no se pudo lanzar** en Arch Linux | D-01, D-02, D-03; DV-01 |
| CP-COM-02 · Microsoft Edge a mano | **Pendiente**, a cargo del equipo | DV-03 |
| CP-COM-03 · Windows 11 con WSL2 | **Pendiente**, a cargo del equipo | DV-03 |
| CP-COM-04 · Python 3.11 y 3.12; PostgreSQL 16 | **Pasa con observación**: pasa con Python 3.11 y 3.12 (391 pasan, 13 omitidas, 0 fallan). **PostgreSQL 16 no estaba instalado** | DV-02 |

Evidencia: `reports/compatibilidad/compatibilidad_2026-11-29.md` y `capturas/` (rama `disenador/sergio-meneses`).
Se probó sobre `e93c02b`. D-01 a D-03 se verificaron corregidos en la regresión, solo en Chromium a 1280×720 y
1366×768; Firefox no se repitió.

### 3.4 Rendimiento, carga y estrés (1814 a 1816)

| Caso | Criterio | Resultado | Evidencia |
|---|---|---|---|
| CP-REN-04 · Tiempo de respuesta de las consultas | p95 ≤ 1 s | **Pasa**: p95 máximo 6,9 ms en reposo y 26,3 ms con un trabajo en curso | `reports/rendimiento/rendimiento_complementario_2026-11-29.md` |
| CP-REN-05 · Pico de memoria durante el procesamiento | ≤ 4 GB | **Pasa**: 1,51 GB | `rendimiento_complementario_2026-11-29.md` |
| CP-CAR-01 · 3 usuarios que procesan | 0 errores 5xx, trabajo ≤ 120 s, p95 de la consulta de estado ≤ 1 s | **Pasa tras corregir D-REN-01**: en `fc70c4d` p95 de 5,8 s (no pasaba); en `c51cfc6` p95 de 23 ms, 0 errores 5xx, trabajo más lento 40,2 s | `reports/rendimiento/carga_2026-11-29.md` y `carga_2026-11-29/` |
| CP-CAR-02 · 5 usuarios durante 15 min | Los mismos | **Pasa tras corregir D-REN-01**: en `fc70c4d` p95 de 6,1 s; en `c51cfc6` p95 de 23 ms, 0 errores 5xx, trabajo más lento 68,4 s | `carga_2026-11-29.md` |
| CP-CAR-03 · 10 que navegan y 1 que procesa | Los mismos | **Pasa con observación** en `fc70c4d` (historial con p95 de 4,6 s por D-REN-01); no se repitió en `c51cfc6` | `carga_2026-11-29.md` |
| CP-EST-01 · Rampa de 5 a 20 usuarios | Punto de quiebre, sin 5xx ni trabajos perdidos | **Pasa**: quiebre de los 120 s entre 10 y 15 usuarios, 0 errores 5xx, 0 trabajos perdidos | `reports/rendimiento/estres_2026-11-29.md` y `estres_2026-11-29/` |
| CP-EST-02 · Archivos y estudios demasiado grandes | Rechazo y API disponible | **Pasa**: 20 de 20 con 422, la API sigue respondiendo, sin archivos a medias | `estres_2026-11-29.md` |
| CP-EST-03 · Caída de PostgreSQL con usuarios activos | Error genérico y recuperación | **Pasa en parte**: error genérico y recuperación sola, pero el trabajo en curso queda colgado | `estres_2026-11-29.md` (D-EST-01) |
| CP-EST-04 · Recuperación | Humo en ≤ 2 min y memoria ±10 % | **Pasa**: humo en 28 s, memoria a +6,9 % | `estres_2026-11-29.md` |

Desviaciones registradas en los informes: Locust corrió en el mismo equipo que la API (RP-06) y los escalones de
CP-EST-01 fueron de 3 min en lugar de 5. Las pruebas de estrés no se repitieron sobre `c51cfc6`.

### 3.5 Usabilidad (1817, Sergio y Juan)

| Caso | Resultado | Evidencia |
|---|---|---|
| RU-01 · 5 participantes completan las tareas T1 a T5 sin asistencia; SUS ≥ 68 | **No ejecutado.** Están listos el guion, el cuestionario SUS y la plantilla de resultados; las sesiones con participantes reales quedan a cargo del equipo. No hay participantes ni resultados registrados | `reports/usabilidad/guion_usabilidad.md`, `cuestionario_SUS.md`, `usabilidad_2026-11-29.md` (rama `disenador/sergio-meneses`) |

### 3.6 Aceptación (1820)

| Caso | Resultado | Evidencia |
|---|---|---|
| CP-ACE · Demostración en vivo y revisión de los criterios del Acta con el Propietario del Proyecto | **No ejecutado.** El acta está preparada con la evidencia de cada criterio y el guion de la demostración; la columna del resultado queda vacía hasta la revisión con el docente | `reports/pruebas/aceptacion_2026-11-29.md` |

## 4. Criterios de aceptación del producto (Acta, sección 3.2)

Estado según la evidencia de las pruebas. La aceptación la da el Propietario del Proyecto; esta tabla no la
reemplaza.

| # | Criterio del Acta | Evidencia | Según las pruebas |
|---|---|---|---|
| 1 | Flujo completo: cargar, procesar, segmentar y ver la ROI en la web (vital) | CP-REG-04 sobre `c51cfc6` (16 de 16 en 26 s), CP-COM-01 en Chromium y Firefox, CP-EST-04 | **Cumplido** |
| 2 | 100 % de los requisitos con solución implementada y evidencia de prueba en la matriz de trazabilidad (vital) | Trazabilidad T7 (`docs/gestion/trazabilidad.md`), anterior a la ampliación; los informes de la fase B | **No cumplido todavía**: RU-01 no tiene evidencia con personas y la matriz con lo de la ampliación (T8) la cierra Yimis en esta misma tarea |
| 3 | Dice medio ≥ 0,80 en el conjunto de prueba, con IoU, condiciones y limitaciones | `informe_metricas_ciclo5.md`; CP-REG-03 (0,8925, IoU 0,8071) | **Cumplido** |
| 4 | Procesamiento de un estudio ≤ 2 min en la infraestructura disponible | RR-01 (máximo 17,5 s); CP-REN-05; CP-CAR-01 y CP-CAR-02 (máximo 68,4 s con 5 usuarios) | **Cumplido** con hasta 10 usuarios que procesan sin pausa; con 15 o más se pasa de 120 s (CP-EST-01) |
| 5 | Aviso de salida experimental y no diagnóstica en todas las pantallas de resultados (vital) | CP-REG-04 (aviso visible en la ROI), aviso fijo del pie en todas las pantallas (`frontend/src/components/Aviso.jsx`), aviso del asistente; el `.zip` exportado lleva el aviso en el resumen (verificación adicional de seguridad) | **Cumplido** |
| 6 | Ningún dato personal no anónimo almacenado, verificado por el Tester antes de cada integración (vital) | CP-SEG-06 (nombres y etiquetas DICOM sintéticas ausentes de la base, el disco y el registro); pruebas de RF-05 y RB-02 en la regresión; verificación de anonimización de los datos | **Cumplido con observación**: la revisión de la base y del almacenamiento se hizo sobre `e93c02b` (CP-SEG-06); sobre `c51cfc6` solo corrieron las pruebas automáticas. No hay un informe aparte del Tester con la revisión de la base de la versión final |

Los criterios de éxito del proyecto (entrega de los entregables, siete ciclos cerrados y aprobación del Propietario)
están en el acta preparada (`aceptacion_2026-11-29.md`); dependen de la entrega y de la revisión con el docente.

## 5. Defectos de la fase B

Los identificadores son los de cada informe. Juan registra estos defectos en el LOGD con su numeración; los que se
corrigieron se aprobaron en la 1818 (RD-27).

| Severidad | Encontrados | Corregidos | Riesgo residual |
|---|---:|---:|---:|
| Crítica o alta | 0 | 0 | 0 |
| Media | 5 | 2 | 3 |
| Baja | 9 | 4 | 5 |
| **Total** | **14** | **6** | **8** |

### Corregidos

| Id | Severidad | Origen | Descripción | Corrección | Verificación |
|---|---|---|---|---|---|
| D-01 | Media | Compatibilidad | A 1280×720 el botón flotante del asistente tapa «Cargar estudio» | Sergio, `9ce5d41` (1818) | CP-REG-04 a 1280×720, sin elementos tapados |
| D-REN-01 | Media | Carga | La carga de un estudio bloquea la API unos 5 s | Yeison, `64cac1c` (1818); prueba `test_carga_no_bloquea.py` | `/api/salud` con espera máxima de 1,7 ms durante una carga; CP-CAR-01 y CP-CAR-02 pasan en `c51cfc6` |
| H1 | Baja | Humo | La API y la interfaz mostraban `v0.6.0` | Yeison, `2a6d220` (1818) | `/api/salud` y la interfaz muestran `0.7.0` |
| H2 | Baja | Humo | Con la sesión iniciada el menú seguía mostrando «Acceso» | Juan, `bcaa058` (1818) | Menú con sesión sin «Acceso» |
| D-02 | Baja | Compatibilidad | El botón flotante tapa «Tiempo total» a 1280×720 | Sergio, `9ce5d41` (1818) | CP-REG-04 a 1280×720 |
| D-03 | Baja | Compatibilidad | A 1920×1080 el contenido queda pegado a la izquierda | Sergio, `9ce5d41` (1818) | Corrección incluida en `fc70c4d`; no se tomó captura a 1920×1080 en la regresión |

### Aceptados como riesgo residual

| Id | Severidad | Origen | Descripción | Por qué se acepta |
|---|---|---|---|---|
| D-SEG-01 | Media | Seguridad | Sin límite de intentos de ingreso (propuesta RT-14) | Decisión de Yimis en la 1818; demo académica con datos públicos y cuentas de prueba |
| D-SEG-04 | Media | Seguridad | starlette 0.41.3 y python-multipart 0.0.20 con avisos altos de DoS | Decisión de Yimis en la 1818; actualizar fastapi pide la regresión completa y no cabía esta noche |
| D-EST-01 | Media | Estrés | Si PostgreSQL se cae con un trabajo en curso, ese trabajo queda «en proceso» hasta reiniciar la API | Decisión de Yimis en la 1818; la demo usa SQLite en el mismo contenedor |
| D-SEG-02 | Baja | Seguridad | Faltan cabeceras CSP, anti-clickjacking, `nosniff` y `Referrer-Policy` | Decisión de Yimis en la 1818 |
| D-SEG-03 | Baja | Seguridad | `/docs`, `/redoc` y `/openapi.json` públicos en la demo | Decisión de Yimis en la 1818; el contrato de la API ya es documentación del proyecto |
| D-SEG-05 | Baja | Seguridad | Método no permitido en la API da 404 en vez de 405 | Cosmético; el informe propone dejarlo documentado |
| D-SEG-06 | Baja | Seguridad | Se pueden enumerar alias (así lo define CU01) | El informe propone aceptarlo y documentarlo |
| D-EST-02 | Baja | Estrés | 10 subidas grandes simultáneas suben la memoria a 2,9 GB durante varios minutos | Decisión de Yimis en la 1818; se relaciona con D-SEG-04 |

## 6. Pendientes a cargo del equipo

Lo que sigue no se hizo y no se da por hecho en ningún documento del cierre.

| Pendiente | Qué falta | Dónde está preparado |
|---|---|---|
| Sesiones de RU-01 | 5 sesiones con participantes reales que no participaron en el proyecto, con el SUS y los hallazgos | `reports/usabilidad/guion_usabilidad.md`, `cuestionario_SUS.md`, `usabilidad_2026-11-29.md` |
| Aceptación del docente | Demostración en vivo y revisión de los criterios del Acta con el Propietario del Proyecto | `reports/pruebas/aceptacion_2026-11-29.md` |
| CP-COM-02 · Edge | Recorrido a mano CU01 a CU06 con `prostate_13`, resultado y captura de la ROI | `compatibilidad_2026-11-29.md`, «Pendientes» |
| CP-COM-03 · Windows 11 con WSL2 | Instalación según `docs/entorno_desarrollo.md` y recorrido | Ídem |
| WebKit (DV-01) | `node recorrido.mjs --navegadores webkit …` en Ubuntu 24.04 o macOS | Ídem |
| PostgreSQL 16 (DV-02) | Suite con `PROSTA_TEST_DATABASE_URL` sobre PostgreSQL 16 (la fase B usó PostgreSQL 18.7) | `backend/tests/integracion/README.md` |
| Repetir en `c51cfc6` lo que se probó antes de la última corrección | Seguridad (CP-SEG-06 y la revisión de la base sin datos personales), CP-CAR-03, estrés y compatibilidad en Firefox | Los mismos informes, con los mismos comandos |

## 7. Conclusión

La versión final `c51cfc6` cumple los criterios del producto que se pueden medir con pruebas: el flujo completo
funciona de punta a punta en Chromium y Firefox, el Dice medio es 0,8925 frente a la meta de 0,80, un estudio se
procesa en unos 15 s (y en 68 s como máximo con 5 usuarios), el aviso no diagnóstico está en todas las pantallas de
resultados y las pruebas no encontraron datos personales guardados. La regresión final pasa completa (405 de 405) y
la fase B no dejó defectos altos ni críticos. Los 8 defectos que quedan, 3 de ellos de severidad media, están
aceptados como riesgo residual y ninguno impide la demostración con un usuario a la vez.

El cierre de pruebas no está completo: faltan las sesiones de RU-01, la revisión de aceptación con el docente y la
compatibilidad en Edge, Windows con WSL2, WebKit y PostgreSQL 16. Mientras falten, el criterio 2 del Acta (requisitos
con evidencia de prueba) no se cumple del todo y la aceptación del producto queda pendiente.

*Uso académico y experimental. Los resultados de Prosta-AI no son un diagnóstico, no sustituyen la valoración de un
profesional de la salud y la aplicación no es un dispositivo médico.*
