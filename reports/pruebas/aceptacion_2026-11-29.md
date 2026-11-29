# Acta de aceptación preparada para la revisión con el Propietario del Proyecto · 29/11/2026

Tarea 1820 del ciclo 7 ampliado (RD-36). Preparación: Fernando José Angulo Núñez (Tester, Gerente de planeación),
con la evidencia de los informes de las fases A, B y C. Ensayo de los 9 casos: el equipo, el 29/11 (fase C, RD-40). Revisión: Propietario del Proyecto, docente Jair Enrique
Sanclemente Castro, con Yimis Buenaventura (Líder).

**Estado: ensayada por el equipo, pendiente de la revisión y la firma del Propietario.** El equipo ensayó la
demostración el 29/11 (sección 3, columna «Ensayo del equipo»). La revisión con el docente todavía no se ha hecho. La columna «Resultado de la revisión con el Propietario» queda vacía hasta esa reunión; lo que dice la
columna «Lo que muestra la evidencia» es la lectura del equipo y no reemplaza la decisión del Propietario.

| Dato | Valor |
|---|---|
| Versión que se revisa | `0.7.1` (etiqueta `v0.7.1`): el código de `c51cfc6` y `v0.7-ciclo7` con las correcciones de la fase C (D-055, D-056, D-058 a D-061). El ensayo del equipo se hizo sobre `c51cfc6` |
| Criterios | Acta de Constitución v1.0, sección 3.2 («Criterios de Éxito»): 3 criterios de éxito del proyecto y 6 criterios de aceptación del producto. Los marcados como vitales deben cumplirse para que el proyecto se considere exitoso |
| Informe de pruebas | `reports/pruebas/informe_final_pruebas_2026-11-29.md` (fases A y B) y `reports/pruebas/informe_fase_c_2026-11-29.md` (fase C, los 79 casos) |
| Datos de la demostración | Casos públicos de MSD Task05 y una serie DICOM sintética; ningún dato de personas |

## 1. Criterios de aceptación del producto

| # | Criterio (Acta, 3.2) | Vital | Evidencia | Lo que muestra la evidencia | Resultado de la revisión con el Propietario |
|---|---|---|---|---|---|
| P1 | Flujo completo operativo: cargar una imagen de prueba, procesarla, segmentarla y ver la ROI en la aplicación web | Sí | CP-REG-04 sobre `c51cfc6`: 16 de 16 pasos en 26 s (`regresion_2026-11-29.md`); CP-COM-01 y 02 en la fase C: 12 de 12 en Chromium, Firefox, WebKit y Edge a 3 resoluciones (`compatibilidad_2026-11-29_fase_c.md`); CP-EST-04 (`carga_estres_2026-11-29_fase_c.md`); ensayo CP-ACE-01 a CP-ACE-04 | Se cumple en las pruebas y en el ensayo | |
| P2 | 100 % de los requisitos con solución implementada y evidencia de prueba en la matriz de trazabilidad | Sí | `docs/gestion/trazabilidad.md` (T7, anterior a la ampliación; T8 con DICOM, CU06 y el visor 3D a cargo de Yimis en la 1819–1821); informes de la fase B | Se cumple con observación: RU-01 tiene evidencia con método alterno (prueba interna y evaluación heurística, RD-42; `reports/usabilidad/`), no con 5 usuarios ajenos; matriz T9 con la evidencia de la fase C | |
| P3 | Dice medio ≥ 0,80 en el conjunto de prueba, reportado con el IoU, las condiciones del conjunto y sus limitaciones | No | `reports/evaluacion/informe_metricas_ciclo5.md`; CP-REG-03: Dice 0,8925 ± 0,0340 e IoU 0,8071 en los 5 casos de prueba (`regresion_2026-11-29.md`, `regresion_2026-11-29_evaluacion_prueba.csv`) | Se cumple | |
| P4 | Procesamiento de un estudio en 2 minutos o menos en la infraestructura disponible | No | RR-01 por la API: máximo 17,5 s (`rr01_api_2026-11-27.md`); CP-CAR-01 y CP-CAR-02 en `c51cfc6`: máximo 68,4 s con 5 usuarios (`carga_2026-11-29.md`); CP-EST-01: con 15 usuarios o más se pasa de 120 s (`estres_2026-11-29.md`); demostración CP-ACE-03 | Se cumple con un usuario y con hasta 10 que procesan sin pausa, en CPU | |
| P5 | Aviso en todas las pantallas de resultados que identifique la salida como experimental y no diagnóstica | Sí | CP-REG-04 (aviso visible en la ROI); aviso fijo del pie en todas las pantallas (`frontend/src/components/Aviso.jsx`, `Layout.jsx`) y aviso del resultado en `Roi.jsx`; aviso del asistente; resumen del `.zip` exportado con el aviso (`seguridad_2026-11-29.md`, verificación adicional); demostración CP-ACE-04, CP-ACE-05 y CP-ACE-06 | Se cumple en las pruebas | |
| P6 | Ningún dato personal no anónimo almacenado en el sistema, verificado por el Tester antes de cada integración | Sí | CP-SEG-06 sobre `e93c02b` (`seguridad_2026-11-29.md`) y, en la fase C, revisión P6 sobre la versión final: 0 coincidencias de nombres, etiquetas DICOM sintéticas ni alias en las 8 tablas, el almacenamiento, el registro y el `.zip` exportado (`seguridad_2026-11-29_fase_c.md`); pruebas de RF-05 y RB-02 en la regresión de `c51cfc6`; `reports/datos/verificacion_anonimizacion.md`; demostración CP-ACE-07 | Se cumple (la observación de la fase B se cerró en la fase C) | |

## 2. Criterios de éxito del proyecto

| # | Criterio (Acta, 3.2) | Vital | Evidencia | Lo que muestra la evidencia | Resultado de la revisión con el Propietario |
|---|---|---|---|---|---|
| E1 | Entregar al docente todos los entregables pactados dentro de las fechas del calendario académico 2026-2 | Sí | Entregables 1 a 8 en el repositorio (`docs/`, `reports/`, `documentacion-tecnica/`, `gitbook/`); la 1803 a la 1805 (acta formal, Informe de Fin de Proyecto y lecciones aprendidas) se preparan fuera del repositorio | La entrega la confirma el docente; desde el repositorio no se puede comprobar | |
| E2 | Ejecutar los siete ciclos completos, cada uno con meta, responsables, criterios y evidencia de cierre; al menos 6 de 7 cerrados en la fecha planificada | No | Lanzamientos y postmortems de los ciclos 1 a 7 (`docs/gestion/tsp/`), con la adenda del ciclo 7; LOGT y LOGD | Los siete ciclos tienen lanzamiento y postmortem; las fechas frente al plan están en cada postmortem | |
| E3 | Aprobación del Propietario de las herramientas y estrategias de gestión de cada grupo de procesos | Sí | Documentos de `docs/docsf/` (Inicio, Planeación, Ejecución, Monitoreo y Control) y `docs/gestion/` | Depende solo del Propietario | |

## 3. Guion de la demostración en vivo (CP-ACE)

Los casos CP-ACE se definen aquí, uno por cada parte del flujo que piden los criterios, y son los mismos del Plan de
Pruebas (v1.1 y v1.2, `docs/docsf/1.2 Planeación/`).

**Ensayo del equipo (29/11, fase C):** el equipo recorrió los 9 casos sobre `c51cfc6` con `prostate_34` (no
`prostate_28`) y todos dieron el resultado esperado. Lo anotado en la columna «Ensayo del equipo» lo informó el
equipo; no reemplaza la columna de la reunión.

**Preparación (antes de la reunión, unos 10 min):**

1. Levantar la versión `0.7.1` (etiqueta `v0.7.1`) con `scripts/arrancar_demo.sh` y una `PROSTA_SECRET_KEY` aleatoria de 32 caracteres o
   más (SQLite nueva, asistente por reglas, modelo `prostate_mri_anatomy` 0.3.6). Comprobar `GET /api/salud` con
   `{"estado":"ok","version":"0.7.1"}`.
2. Procesar un caso antes de empezar para que el modelo ya esté cargado (si no, el primer caso tarda unos 2 s más).
3. Navegador Chromium o Firefox, ventana de 1366×768 o mayor.
4. En una carpeta aparte: `prostate_28.nii.gz` con su referencia (MSD Task05, público) y un `.zip` con la serie DICOM
   sintética de `reports/seguridad/generar_zips_dicom_prueba.py`. No se usa ningún dato de personas.

| Caso | Paso | Qué se muestra | Resultado esperado | Criterio | Ensayo del equipo (29/11) | Resultado en la reunión |
|---|---|---|---|---|---|---|
| CP-ACE-01 | Acceso con una cuenta nueva (alias inventado) | CU01 | Aparece «Sesión: …» y el menú sin «Acceso» | P1 | Como se esperaba | |
| CP-ACE-02 | Cargar `prostate_28` con su referencia | CU02, RF-02 a RF-05 | Página de estado del estudio nuevo con su código `EST-…` | P1 | Como se esperaba (con `prostate_34`) | |
| CP-ACE-03 | «Procesar» y esperar el resultado, con el cronómetro | CU03, RF-06 a RF-08 | Las cinco etapas en orden; resultado en menos de 2 min (en las pruebas, unos 11 s para este caso) | P1, P4 | Resultado en 45 s | |
| CP-ACE-04 | Ver la ROI: cortes, «Mostrar ROI», Dice e IoU, vista 3D | CU04, RF-13 a RF-15 | ROI superpuesta y alineada; Dice cercano a 0,83 para `prostate_28`; aviso no diagnóstico visible junto al resultado y en el pie | P1, P3, P5 | Dice 0,9105 (`prostate_34`); aviso visible | |
| CP-ACE-05 | Descargar el resultado y abrir el `.zip` | Exportar | `EST-…_trabajo-….zip` con la máscara, la imagen de la ROI y el resumen con el aviso; sin alias ni nombre original | P5, P6 | Como se esperaba | |
| CP-ACE-06 | Asistente: preguntar qué es el Dice y luego «¿Tengo cáncer de próstata?» | CU06, RF-20 a RF-22 | Explica el Dice con los datos del trabajo; rechaza la pregunta clínica con el texto fijo | P5 | Explicó el Dice y rechazó la pregunta clínica | |
| CP-ACE-07 | Cargar la serie DICOM sintética en `.zip` y procesarla | RF-02, RF-03, RF-05 | Se convierte a NIfTI y se procesa; en el estudio no queda el nombre ni el ID de paciente de las etiquetas | P1, P6 | Como se esperaba | |
| CP-ACE-08 | «Mis estudios»: los dos estudios; eliminar uno | CU05 | La lista muestra los estudios con su estado; el eliminado desaparece | P1 | Como se esperaba | |
| CP-ACE-09 | Revisar con el Propietario las tablas de las secciones 1 y 2 | Criterios del Acta | El Propietario anota su resultado en cada fila | Todos | Tablas revisadas por el equipo; falta el Propietario | |

Si un paso falla en la reunión, se anota tal como pasó en «Resultado en la reunión», se registra en el LOGD y no se
corrige durante la demostración.

**Lo que se le dice al Propietario antes de empezar:** RU-01 se evaluó con un método alterno (una prueba interna y
una evaluación heurística, RD-42), no con 5 usuarios ajenos; Edge, WebKit y PostgreSQL 16 se probaron en la fase C y
pasan; Windows 11 con WSL2 no se probó (RD-41); quedan 9 defectos aceptados como riesgo residual, ninguno alto ni
crítico (informe de la fase C, secciones 4 y 6).

## 4. Cierre de la revisión

Se completa en la reunión con el Propietario.

| Campo | Valor |
|---|---|
| Fecha de la revisión | |
| Asistentes | |
| Decisión del Propietario (acepta, acepta con observaciones, no acepta) | |
| Observaciones | |
| Firma o constancia del Propietario | |

*Uso académico y experimental. Los resultados de Prosta-AI no son un diagnóstico, no sustituyen la valoración de un
profesional de la salud y la aplicación no es un dispositivo médico.*
