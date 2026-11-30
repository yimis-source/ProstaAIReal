# Lanzamientos y postmortems de los ciclos

Registros TSP de cada ciclo: el lanzamiento fija objetivos, alcance, tareas y horas; el postmortem compara el plan con lo real. Se completan con el registro de tiempos (LOGT) y el de defectos (LOGD).

## Ficha

| Campo | Detalle |
|---|---|
| Paquete EDT | 1.4.1 (ciclo planning y ciclo review de cada ciclo) |
| Fecha y versión | Del ciclo 1 (octubre de 2026) al postmortem del ciclo 7 (28/11/2026), la ampliación del ciclo 7 de la noche del 28/11 (RD-36), la fase C del 29/11 (RD-40) y la tarea 1827 del 29/11 (RD-43); LOGT versión L20 y LOGD versión D7.4 del 29/11/2026 |
| Autores | Fernando José Angulo Núñez (Gerente de planeación): lanzamientos, postmortems y LOGT; Juan David Riascos Erazo (Gerente de calidad y proceso): LOGD |
| Formato | Markdown en el repositorio |

## Contenido principal

* **Ciclos 1 a 5:** cerrados el 25/10 (`v0.1-ciclo1`), el 30/10 (`v0.2-ciclo2`), el 10/11 (`v0.3-ciclo3`), el 12/11 (`v0.4-ciclo4`) y el 23/11 (`v0.5-ciclo5`). Los ciclos 3 y 4 se replanificaron para adelantar su cierre.
* **Desviación de horas por ciclo,** según el postmortem del ciclo 6: C1 +15 %, C2 +17 %, C3 +16 %, C4 +7 %, C5 +9 % y C6 +9 %.
* **Lanzamiento del ciclo 6 (24/11):** trae la replanificación de los ciclos 6 y 7 por el adelanto de la entrega al 28/11 y el recorte del alcance con MoSCoW; 18 tareas (1700 a 1717) y 81 h en cuatro días.
* **Postmortem del ciclo 6 (27/11):** las 18 tareas terminadas; 88 h reales frente a 81 h plan (+9 %); valor ganado del 100 %; 21 defectos del ciclo en el LOGD; código congelado el 27/11 a media tarde con `v0.6-ciclo6`. Entregó CU01 a CU05 (CU02 solo con NIfTI); quedaron fuera CU06, el visor 3D y DICOM, y RU-01 no se hizo con personas.
* **Lecciones del ciclo 6:** el contrato de la API antes del código permitió trabajar en paralelo; integrar un día antes del cierre dio tiempo de corregir; un requisito se mide sobre la versión que se entrega.
* **Lanzamiento del ciclo 7 (25/11) y su replanificación (27/11):** el cierre del ciclo 7 pasa al 27/11, junto con el del ciclo 6, y el plan sube de 27 h a 30 h (documentación técnica, README y GitBook). El 28/11 queda como margen. El acta de aceptación, el Informe de Fin de Proyecto y las lecciones aprendidas se preparan fuera del repositorio.
* **Postmortem del ciclo 7 (28/11):** cierre documental con las seis tareas del repositorio terminadas; 25,5 h reales frente a 20 h plan (+28 %, la desviación más alta del proyecto); trazabilidad T7, RA-01 cumplido con observaciones y RU-01 no realizada.
* **Ampliación del ciclo 7 (28/11, noche; RD-36):** con el tiempo que quedó tras el cierre documental, el equipo volvió a meter DICOM en `.zip`, el asistente CU06 y el visor 3D, preparó la demostración en un contenedor y ejecutó la fase B del Plan de Pruebas v1.0 sobre la versión final. Son 26 h de plan (tareas 1809 a 1825; el inicio CU00, eliminar y exportar se registraron en los commits como 1826) y el plan del ciclo sube de 30 h a 56 h (LOGT L16). El ciclo se cierra el 29/11 en la mañana con `v0.7-ciclo7` al terminar la ampliación; los resultados de las pruebas están en [Pruebas de la fase B](../1.3-ejecucion/pruebas-fase-b.md).
* **Fase C del Plan de Pruebas (29/11, después del cierre; RD-40):** C1 a C4 (plan 8 h, real 6,25 h) y dos tareas sin plan (correcciones y versión 0.7.1, 1 h; informe y documentos, 2 h); el plan del ciclo 7 sube de 56 h a 64 h (LOGT L18). Sus correcciones (D-055, D-056, D-058 a D-061) entran en la 0.7.1. Resultados en [Pruebas de la fase C](../1.3-ejecucion/pruebas-fase-c.md).
* **Tarea 1827 (29/11, sin plan; RD-43; LOGT L19):** rediseño de la interfaz igual a las pantallas originales, visor 3D con la ROI dentro del volumen, D-062, logo y ajustes de las animaciones, revisión e integración de los PR #119 a #126 y corrección de la documentación: 9 h reales (Sergio 5 h; Yimis y Fernando 1,25 h cada uno; Juan y Yeison 0,75 h cada uno). La versión sigue siendo 0.7.1 (`v0.7.1`).
* **Cifras finales del ciclo 7:** 64 h de plan y 76,75 h reales (19 h sin plan); valor ganado 64 h de 64 (100 %, LOGT L20): la 1803 a la 1805 se entregaron fuera del repositorio y la 1820 quedó terminada en la parte del equipo; solo falta la firma del Propietario en el acta. En L19 era 53 h de 64 (82,8 %).
* **Valor ganado del proyecto:** 451 h plan de 451 (**100 %**, LOGT L20; en L19, 440 h, 97,6 %). El desarrollo está terminado. Las tareas terminadas con plan suman 440 h de plan y 491,75 h reales (+12 %); con la 1820 y las tareas sin plan, el proyecto registra 511,75 h reales.
* **LOGT y LOGD:** horas plan y reales por tarea, ayudas entre integrantes y valor ganado; defectos D-001 a D-062 (62) con su fase de inyección y de remoción (21 del ciclo 6 y 31 del ciclo 7, con la ampliación y las fases B y C; D-062, de la 1827, es el último). D-006 («Ejecutar» en lugar de «Procesar»), abierto desde el ciclo 2, quedó cerrado el 27/11.
* **Marco:** los artefactos y las métricas están descritos en [Artefactos de control TSP](artefactos-tsp.md); la replanificación, en [Replanificación de los ciclos 6 y 7](replanificacion-ciclos-6-y-7.md); la decisión de ampliar el ciclo 7, la de la fase C y la de integrar el rediseño en la 0.7.1, en el [Registro de decisiones](../1.5-cierre/registro-de-decisiones.md) (RD-36, RD-40 y RD-43).

## Documento original

* [Metodología TSP (Markdown)](../carpeta-docs.md) — `docs/gestion/metodologia_tsp.md`
* [Lanzamientos y postmortems de los ciclos 1 a 5 (Markdown)](../carpeta-docs.md) — `docs/gestion/tsp/ciclo1_lanzamiento.md` a `docs/gestion/tsp/ciclo5_postmortem.md`
* [Lanzamiento del ciclo 6 (Markdown)](../carpeta-docs.md) — `docs/gestion/tsp/ciclo6_lanzamiento.md`
* [Postmortem del ciclo 6 (Markdown)](../carpeta-docs.md) — `docs/gestion/tsp/ciclo6_postmortem.md`
* [Lanzamiento del ciclo 7, con la replanificación del 27/11 y la ampliación del 28/11 (Markdown)](../carpeta-docs.md) — `docs/gestion/tsp/ciclo7_lanzamiento.md`
* [Postmortem del ciclo 7 (Markdown)](../carpeta-docs.md) — `docs/gestion/tsp/ciclo7_postmortem.md`
* [Registro de tiempos, LOGT (Markdown)](../carpeta-docs.md) — `docs/gestion/tsp/LOGT_registro_tiempos.md`
* [Registro de defectos, LOGD (Markdown)](../carpeta-docs.md) — `docs/gestion/tsp/LOGD_registro_defectos.md`
