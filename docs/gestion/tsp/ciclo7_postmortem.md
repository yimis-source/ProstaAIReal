# Postmortem del ciclo 7 · Cierre académico

**Autor:** Fernando José Angulo Núñez (Gerente de planeación) · **Fecha:** 28/11/2026 · **Proyecto:** Prosta-AI, Universidad Santiago de Cali 2026-2 · **Adendas:** 29/11/2026: sección 12 (ampliación del 28/11 y fase B), sección 13 (fase C del Plan de Pruebas, RD-40) y sección 14 (después de la fase C, RD-43) · **Última actualización:** 29/11/2026, con el LOGT L19

## 1. Resumen

El ciclo 7 es el último del proyecto: documentación final, reproducibilidad, riesgos residuales, decisiones y cierre (Entregable 8, hito H009). El plan original del Acta lo ponía del 03/12 al 09/12. El lanzamiento del 25/11 (`ciclo7_lanzamiento.md`) lo dejó del 25/11 al 28/11, en paralelo con el ciclo 6, por el adelanto de la entrega final al 28/11, y la replanificación del 27/11 lo adelantó al 27/11, para cerrarlo junto con el ciclo 6 (RD-35). El ciclo cerró el 28/11: el trabajo sobre la versión congelada se hizo el 27/11, pero las correcciones de la revisión de calidad, la trazabilidad T7 y los PR finales se integraron el 28/11.

Las seis tareas del ciclo que viven en el repositorio (1800, 1801, 1802, 1806, 1807 y 1808) están terminadas; la 1807, con RU-01 no realizada. La 1803, la 1804 y la 1805 (acta de aceptación, Informe de Fin de Proyecto y lecciones aprendidas) son entregables del curso que Yimis prepara fuera del repositorio: aquí no hay horas ni evidencia de ellas y este postmortem no da su estado.

Qué quedó al cierre:

| Tema | Resultado |
|---|---|
| Documentación técnica (1802) | Toda `documentacion-tecnica/` revisada y actualizada contra `v0.6-ciclo6` (introducción, instalación, uso, arquitectura, flujo, código, decisiones y limitaciones), con `frontend/README.md` y `backend/tests/integracion/README.md` (rama `desarrollador/yeison-bolanos`, de `1aeb7e6` a `a5e5aa1`) |
| README y GitBook (1806) | README de la raíz con el estado final, los casos de uso, los resultados y la instalación; GitBook con los ciclos 6 y 7, el contrato de la API, RR-01, la trazabilidad y el cierre; `docs-tecnicos/modelo-y-licencias.md` con la decisión final del modelo; correcciones del entorno que salieron de RA-01 (`3b3ea66`) |
| Trazabilidad T7 (1808) | Must: 27 de 29 implementados y 2 parciales (RF-02 y RF-03, sin DICOM). Should: 5 implementados, RA-01 cumplido con observaciones y RU-01 no realizada. Could: los 3 (RF-20 a RF-22, CU06) fuera de la versión entregada (`docs/gestion/trazabilidad.md`, `4869c06`) |
| RA-01 (1807) | Se cumple con observaciones: desde un clon limpio, 241 pruebas en verde y `prostate_34` con Dice 0,910 e IoU 0,836 por la API. De las diez desviaciones, siete ya están corregidas, dos quedan como limitaciones (transitivas sin fijar y proxy de Vite fijo en el puerto 8000) y una es del procedimiento (`reports/reproducibilidad/ra01_2026-11-27.md`, secciones 6 y 7) |
| RU-01 | No realizada; queda como riesgo residual (RT-08, RD-35) |
| Revisión de calidad de la documentación (Juan, 1806) | 24 hallazgos sobre 88 archivos: 18 abiertos para otros integrantes, corregidos todos el 28/11; 5 de Juan cerrados en la propia revisión; 1 del código congelado aceptado como riesgo residual (RC-19). D-033 al LOGD (`docs/gestion/cierre/revision_calidad_documentacion.md`) |
| Riesgos residuales v1.1 (1801) | 27 riesgos: 6 cerrados, 8 mitigados, 2 abiertos (10 y 12) y 11 aceptados; se agrega RT-13 con las observaciones de RA-01 (`docs/gestion/cierre/riesgos_residuales.md`) |
| Registro de decisiones v1.1 (1801) | 35 decisiones; se agregan RD-34 (DICOM fuera) y RD-35 (cierre del ciclo 7 el 27/11 y RU-01 como riesgo residual) (`docs/gestion/cierre/registro_decisiones.md`) |
| Código | Sin cambios: congelado desde `v0.6-ciclo6` (RD-27). El mensaje de DICOM de `io.py` queda desactualizado como riesgo residual (RT-04) |

## 2. Plan frente a real

| ID | Tarea | Responsable | Plan h | Real h | Estado | Evidencia |
|---|---|---|---:|---:|---|---|
| 1800 | Lanzamiento del ciclo 7 (y replanificación del 27/11) | Fernando | 2 | 2 | Terminada (25/11; replanificación el 27/11) | `ciclo7_lanzamiento.md` |
| 1801 | Riesgos residuales y registro de decisiones, versiones 1.0 y 1.1 | Juan | 3 | 5 | Terminada (26/11; versión 1.1 el 27/11) | `docs/gestion/cierre/riesgos_residuales.md`, `registro_decisiones.md` |
| 1802 | Documentación técnica | Yeison (toda; la parte de Sergio pasó a Yeison el 27/11) | 5,5 | 6,5 | Terminada (27/11; correcciones RC-01 y RC-02 el 28/11) | `documentacion-tecnica/`, `frontend/README.md`, `backend/tests/integracion/README.md` |
| 1803 | Acta de aceptación | Sergio (fuera del repositorio, a cargo de Yimis) | 2 | — | Fuera del repositorio | — |
| 1804 | Informe de Fin de Proyecto (OpenPM²) | Sergio / Yimis (fuera del repositorio, a cargo de Yimis) | 5 | — | Fuera del repositorio | — |
| 1805 | Lecciones aprendidas en el registro del curso | Juan (fuera del repositorio, a cargo de Yimis) | 3 | — | Fuera del repositorio | — |
| 1806 | README, GitBook, `docs-tecnicos/` y `reports/`, con la revisión de calidad | Yimis (5 h) / Juan (1,5 h) | 3,5 | 6,5 | Terminada (27/11; correcciones RC-03 a RC-14 el 28/11) | `README.md`, `gitbook/`, `docs-tecnicos/`, `revision_calidad_documentacion.md` |
| 1807 | RA-01 y registro de RU-01 como riesgo residual | Fernando | 3 | 2,5 | Terminada (27/11) con RU-01 no realizada | `reports/reproducibilidad/ra01_2026-11-27.md`; RT-08 en los riesgos residuales |
| 1808 | Postmortem, LOGT final, trazabilidad T7 y cierre | Fernando (2 h) / Yimis (1 h) | 3 | 3 | Terminada (28/11) | Este documento, `LOGT_registro_tiempos.md` (L15), `trazabilidad.md` (T7) |
| | **Total en el repositorio** | | **20** | **25,5** | | |
| | **Total del ciclo, con la 1803 a la 1805** | | **30** | — | | |

**Desviación del ciclo** (tareas en el repositorio): +28 % (25,5 h reales frente a 20 h plan). Es la más alta del proyecto: C1 +15 %, C2 +17 %, C3 +16 %, C4 +7 %, C5 +9 %, C6 +9 %, C7 +28 %.

| ID | Plan h | Real h | Desviación | Por qué |
|---|---:|---:|---:|---|
| 1800 | 2 | 2 | 0 % | 1,5 h el 25/11 y 0,5 h de la replanificación del 27/11 |
| 1801 | 3 | 5 | +67 % | La versión 1.1 de los dos documentos (1,5 h) no estaba en el plan: el estado de las filas «se revisa al congelar el código», RT-13, RD-34 y RD-35 |
| 1802 | 5,5 | 6,5 | +18 % | Se revisó toda la carpeta contra la versión congelada, y lo de `backend/uv.lock` se corrigió dos veces (`952a116` y, por RC-01, `a5e5aa1`) |
| 1806 | 3,5 | 6,5 | +86 % | A lo del plan se sumaron las correcciones del entorno que salieron de RA-01 y las de la revisión de calidad (RC-03 a RC-14); la revisión de Juan cubrió 88 archivos, no solo el README y el GitBook |
| 1807 | 3 | 2,5 | -17 % | RA-01 en 2,5 h; RU-01 no se realizó |
| 1808 | 3 | 3 | 0 % | Yimis 1 h en la T7; Fernando 2 h en el postmortem y el LOGT |

Por fecha (en el repositorio):

| Fecha | Tareas | Plan h | Real h |
|---|---|---:|---:|
| 25/11 | 1800 | 2 | 1,5 |
| 26/11 | 1801 (versión 1.0) | 3 | 3,5 |
| 27/11 y 28/11 | Replanificación (1800), 1801 (versión 1.1), 1802, 1806, 1807 y 1808 | 15 | 20,5 |
| **Total** | | **20** | **25,5** |

El plan replanificado ponía las 15 h del tercer renglón el 27/11; el trabajo sobre la versión congelada se hizo ese día y las correcciones y la 1808 el 28/11. No se registraron las horas por separado para cada una de esas dos fechas.

**Ayudas:** no se registraron ayudas en el ciclo 7. La parte de Sergio en la 1802 (2,75 h de plan) pasó a Yeison el 27/11: es un cambio de responsable, no una ayuda.

**Por persona** (tareas en el repositorio; el plan de la 1802 se cuenta entero para Yeison):

| Persona | Plan h | Real h | Desviación | Días con horas | h/día |
|---|---:|---:|---:|---:|---:|
| Yimis | 4,5 | 6 | +33 % | 2 (27/11 y 28/11) | 3,0 |
| Juan | 5 | 6,5 | +30 % | 2 (26/11 y 27/11) | 3,2 |
| Sergio | 0 | 0 | — | — | — |
| Yeison | 5,5 | 6,5 | +18 % | 2 (27/11 y 28/11) | 3,2 |
| Fernando | 5 | 6,5 | +30 % | 3 (25/11, 27/11 y 28/11) | 2,2 |
| **Equipo** | **20** | **25,5** | **+28 %** | | **2,9** |

Las horas del ciclo 7 se suman a las del ciclo 6 en las mismas fechas: el 27/11 el equipo tenía 42 h de plan entre los dos ciclos. Las 10 h de la 1803 a la 1805 (Sergio 4,5 h, Yimis 2,5 h y Juan 3 h según el lanzamiento) no están en la tabla.

## 3. Fechas

Se mide contra tres planes: el original del Acta (ciclo 7 del 03/12 al 09/12, H009 el 09/12), el lanzamiento del 25/11 (25/11 al 28/11, H009 el 28/11, 27 h) y la replanificación del 27/11 (25/11 al 27/11, H009 el 27/11, 30 h).

| Tarea | Replanificación (27/11) | Lanzamiento (25/11) | Real | Frente a la replanificación | Frente al lanzamiento |
|---|---|---|---|---|---|
| Inicio y lanzamiento (1800) | 25/11 | 25/11 | 25/11 | a tiempo | a tiempo |
| 1801, versión 1.0 | 26/11 | 26/11 | 26/11 | a tiempo | a tiempo |
| Replanificación | 27/11 | — | 27/11 a primera hora | — | — |
| 1801, versión 1.1 | 27/11 | 28/11 (dentro de la 1807 y la 1808) | 27/11 por la noche | a tiempo | 1 día antes |
| 1802 | 27/11 | 27/11 y 28/11 | 27/11; correcciones de la revisión el 28/11 | 1 día tarde en las correcciones | a tiempo |
| 1807 (RA-01) | 27/11 | 28/11 | 27/11 | a tiempo | 1 día antes |
| Revisión de calidad de la documentación (1806, Juan) | 27/11 | 28/11 | 27/11 por la noche | a tiempo | 1 día antes |
| 1806 (Yimis) | 27/11 | 28/11 | 27/11; correcciones de la revisión el 28/11 | 1 día tarde en las correcciones | a tiempo |
| Trazabilidad T7 (1808) | 27/11 | 28/11 | 28/11 | 1 día tarde | a tiempo |
| Postmortem y LOGT final (1808) | 27/11 | 28/11 | 28/11 | 1 día tarde | a tiempo |
| Cierre del ciclo (H009) | 27/11 | 28/11 | 28/11 | 1 día tarde | a tiempo |

Contra la replanificación del 27/11, el ciclo cerró un día tarde: el trabajo sobre la versión congelada se terminó el 27/11, pero la revisión de calidad salió esa noche y sus correcciones, la T7 y los PR finales se integraron el 28/11, el día que la replanificación dejaba como margen. Contra el lanzamiento del 25/11 cerró en su fecha, y contra el plan original del Acta, 11 días antes del hito (09/12). El ciclo duró 4 días en lugar de 7.

## 4. Defectos del ciclo

Dos defectos del ciclo 7 en el LOGD (versión D6.4), 0,2 h de corrección en total. Los dos los encontró la revisión (rendimiento de revisión: 2 de 2, 100 %).

| ID | Fecha | Tarea | Tipo | Inyectado → removido | Descripción corta |
|---|---|---|---:|---|---|
| D-024 | 26/11 | 1801 | 10 | DIS → REV | En los riesgos residuales, el riesgo 7 contaba D-022 entre los defectos de interfaz; en el LOGD es tipo 80 |
| D-033 | 27/11 | 1801 | 10 | DIS → REV | La evidencia de RD-06 citaba una ruta que no existe desde la raíz (RC-20) |

Los demás hallazgos de la revisión de calidad (RC-01 a RC-19 y RC-21 a RC-24) son de documentación y se registraron como hallazgos, no como defectos del LOGD. Con D-033, el acumulado del proyecto es de 33 defectos (21 del ciclo 6), con un rendimiento de revisión de 12 de 33 (36 %).

## 5. Valor ganado

Ciclo 7: 20 h plan de 30 (66,7 %): 1800 6,7 %, 1801 10,0 %, 1802 18,3 %, 1806 11,7 %, 1807 10,0 % y 1808 10,0 %. La 1807 cuenta entera: se da por terminada con la parte de RU-01 no realizada, como decidió la replanificación (RD-35). La 1803, la 1804 y la 1805 (10 h plan: 6,7 %, 16,7 % y 10,0 %) no suman, porque en el repositorio no hay evidencia de su entrega; el ciclo llega a 30 h de 30 (100,0 %) cuando Yimis registre esa entrega.

| Fecha | Valor ganado acumulado del ciclo (sobre 30 h) |
|---|---:|
| 25/11 | 2 h (6,7 %) |
| 26/11 | 5 h (16,7 %) |
| 27/11 | 8 h (26,7 %): se terminó la 1807 (RA-01); la 1802 y la 1806 avanzaron, pero se terminaron con las correcciones del 28/11 |
| 28/11 | 20 h (66,7 %) |

Acumulado del proyecto: 407 h plan ganadas de 417 (97,6 %); 417 h de 417 cuando se registre la entrega de la 1803 a la 1805. En el repositorio, el proyecto suma 407 h plan y 460,5 h reales (+13 %).

## 6. Decisiones del ciclo

El detalle y la evidencia de cada una están en `docs/gestion/cierre/registro_decisiones.md` (versión 1.1).

| Decisión | Con qué evidencia | Resultado |
|---|---|---|
| Cerrar el ciclo 7 el 27/11, junto con el ciclo 6, con 30 h de plan; RU-01 como riesgo residual (RD-35) | Replanificación del 27/11 en el lanzamiento | El trabajo sobre la versión congelada se hizo el 27/11; el cierre se integró el 28/11 |
| DICOM fuera de la versión entregada (RD-34) | No quedó tiempo después de CU04 y RR-01 el 27/11 | RF-02 y RF-03 parciales en la T7; RT-04 aceptado |
| La documentación se revisa contra `v0.6-ciclo6` y RA-01 la sigue tal como está | Lanzamiento, riesgo 10 | RA-01 encontró diez desviaciones, siete corregidas el mismo ciclo |
| El código no se toca para corregir la documentación (RD-27) | Revisión de calidad, RC-19 | Las correcciones fueron solo de texto; el mensaje de DICOM de `io.py` queda como riesgo residual |
| Los entregables 1803 a 1805 se preparan fuera del repositorio | Replanificación del 27/11 | En el repositorio no se registran sus horas ni su estado |

## 7. Qué funcionó

- RA-01 lo hizo alguien que no escribió las instrucciones y siguiendo solo el repositorio. Las diez desviaciones salieron antes de entregar y siete se corrigieron en el mismo ciclo, sin tocar el código congelado.
- La revisión de calidad de Juan se hizo sobre la combinación de todas las ramas, no sobre cada una por separado. Así aparecieron las contradicciones entre ramas (RC-01) y las cifras que no coincidían, con responsable y corrección propuesta para cada hallazgo.
- Los 18 hallazgos abiertos para otros integrantes se corrigieron todos el 28/11, y los 6 medios antes de la entrega, como pedía la revisión.
- Las cifras del proyecto (Dice, RR-01, horas y defectos del ciclo 6, versión del paquete y revisión de Alembic) coinciden en todos los documentos con su fuente, según la revisión.
- Tener por escrito desde el lanzamiento que la 1803, la 1804 y la 1805 se hacen fuera del repositorio evitó contar como hechas horas que no tienen evidencia aquí.
- La trazabilidad T7, los riesgos residuales y el registro de decisiones dicen lo mismo sobre lo que quedó fuera (CU06, visor 3D, DICOM y RU-01).

## 8. Qué no funcionó

- **Cerramos dos ciclos el mismo día.** La replanificación del 27/11 juntó lo que quedaba del ciclo 6 y todo el ciclo 7: 42 h de plan del equipo en un día. El trabajo sobre la versión congelada cupo, pero la revisión de calidad salió por la noche y sus correcciones pasaron al 28/11, el día de margen. El cierre que fijaba la replanificación (27/11) no se cumplió.
- **Las ramas en paralelo se contradijeron.** Yeison y Yimis escribieron el 27/11 sobre `backend/uv.lock` al mismo tiempo: una rama decía que no estaba ignorado y la otra ya lo ignoraba en `.gitignore`. Al integrarlas, el texto contradecía el repositorio, y tuvo que corregirlo la revisión (RC-01). Pasó lo mismo con el GitBook frente a las versiones 1.1 de riesgos y decisiones (RC-10, RC-11) y con el LOGD (RC-12).
- **Commits que citaban PR antes de integrarlos.** Algunos commits del 27/11 citaban PR que solo se integraron el 28/11 y hubo que mover esas referencias a esa fecha.
- **PR abiertos desde la cuenta equivocada o en sentido contrario.** Se repitió lo del ciclo 6: el 27/11 se abrió un PR desde la cuenta del líder y con la base y la rama invertidas (#99), que se cerró sin fusionar y se rehízo (#100).
- **RU-01 no se hizo.** Es la única prueba con personas que pedía la SRS y queda sin evidencia; el criterio de usabilidad queda como riesgo residual.
- **La 1806 se estimó corta.** Se planeó como una actualización del README y el GitBook y terminó en 6,5 h (+86 %), con las correcciones del entorno y una revisión de 88 archivos.
- **Etiqueta citada antes de crearla.** Varios documentos citaban `v0.6-ciclo6` como hecha cuando todavía no existía (RC-13).

## 9. Pendientes que quedan fuera del proyecto

| Pendiente | Dónde queda registrado |
|---|---|
| CU06, asistente con agentes de IA (RF-20 a RF-22): versión posterior | Trazabilidad T7, «Alcance excluido y no realizado»; RT-05 |
| Carga de DICOM en `.zip` (parte de RF-02 y RF-03) | RD-34; RT-04 |
| Visor 3D (no es requisito de la SRS) | Trazabilidad T7; riesgos residuales |
| RU-01, usabilidad con personas | RD-35; RT-08 |
| `backend/uv.lock` sin versionar y transitivas sin fijar (RA-01, D-2) | `documentacion-tecnica/limitaciones.md`; RT-13 |
| Mensaje de DICOM en `backend/prosta_ai/pipeline/io.py`, desactualizado (código congelado) | Revisión de calidad, RC-19; RT-04 |
| Entregables 1803, 1804 y 1805 (acta de aceptación, Informe de Fin de Proyecto y lecciones aprendidas) | Fuera del repositorio, a cargo de Yimis; su entrega la registra Yimis y con ella el valor ganado del ciclo llega a 100 % |
| Etiqueta `v0.7-ciclo7` | Se crea en el merge `desarrollo` → `main` del cierre (Yimis, 1808) |

## 10. Lecciones

1. Cerrar dos ciclos el mismo día deja sin tiempo la revisión. Si volvemos a juntar cierres, dejamos la revisión de calidad y sus correcciones en un día propio desde el plan, no en el margen.
2. Cuando dos ramas escriben sobre lo mismo el mismo día, acordamos quién lo cambia y el otro lo cita después de integrar. La revisión sobre la combinación de las ramas encontró lo que ninguna rama sola mostraba, así que la hacemos siempre antes de cerrar.
3. Citamos un PR o una etiqueta cuando ya existen. Si todavía no, citamos la rama y el commit, como hizo la T7.
4. La prueba de reproducibilidad la hace alguien que no escribió las instrucciones y sigue solo lo que dicen. Es la forma más barata que encontramos de saber si la documentación sirve.
5. Las tareas de «actualizar documentación» al final de un proyecto no son pequeñas: las estimamos contando las correcciones que van a salir de las pruebas y de la revisión.
6. Si un requisito no se va a hacer, lo decimos en el plan, en la trazabilidad y en los riesgos residuales con las mismas palabras, como hicimos con RU-01 y DICOM.
7. Las horas de lo que se hace fuera del repositorio no se registran aquí sin evidencia; el valor ganado queda abierto hasta que haya una.

## 11. Medición contra el plan original (metodología, sección 9)

| Aspecto | Plan original (Acta) | Lanzamiento (25/11) | Replanificación (27/11) | Real |
|---|---|---|---|---|
| Fechas del ciclo | 03/12–09/12 (7 días) | 25/11–28/11 (4 días) | 25/11–27/11 (3 días) | 25/11–28/11 (4 días) |
| Hito H009 | 09/12 | 28/11 | 27/11 | 28/11: un día tarde frente a la replanificación, a tiempo frente al lanzamiento, 11 días antes del original |
| Horas | El plan de horas del ciclo es el del lanzamiento | 27 h | 30 h | 25,5 h reales en el repositorio frente a 20 h de plan (+28 %); 10 h de plan fuera del repositorio sin registrar |
| Valor ganado | — | — | 30 h | 20 h de 30 (66,7 %) |
| Alcance | Entregable 8: documentación final, instrucciones de ejecución, decisiones técnicas, riesgos residuales, aprendizajes, conclusiones y recomendaciones | Igual, con RA-01 y RU-01 corta con 3 estudiantes | Igual, con RU-01 como riesgo residual y la 1803 a la 1805 fuera del repositorio | Documentación técnica, README, GitBook, RA-01, riesgos residuales, decisiones, T7, postmortem y LOGT en el repositorio; RU-01 no realizada; la 1803 a la 1805, fuera del repositorio |

Contra la replanificación del 27/11, el ciclo cerró un día tarde y con un 28 % más de horas en las tareas del repositorio. Contra el lanzamiento, cerró en su fecha. Contra el plan original, cerró 11 días antes, sin RU-01 y con los entregables del curso fuera del repositorio.

## 12. Adenda: ampliación del 28/11 y fase B (29/11)

**Fecha de la adenda:** 29/11/2026 · **Autor:** Fernando José Angulo Núñez (Gerente de planeación). Las secciones 1 a 11 se conservan como se escribieron en el cierre documental del 28/11. Esta adenda mide la ampliación contra su propio plan (sección «Ampliación (28/11, noche)» de `ciclo7_lanzamiento.md`, RD-36: 26 h, todo el 28/11 por la noche) y da las cifras del ciclo con la ampliación. Se escribió con el LOGT L17 y se actualizó el 29/11 con el LOGT L18: la 1817 (RU-01) quedó terminada con método alterno (RD-42) y la 1820 suma el ensayo de los 9 casos (real 1 h: Fernando 0,5 h y Yimis 0,5 h). Las cifras de la fase C están en la sección 13 y las de después de la fase C, en la 14.

### 12.1 Resumen

La noche del 28/11 ampliamos el ciclo 7 con lo aplazado el 24/11 (DICOM en `.zip`, el asistente CU06 por reglas, el visor 3D y la demostración desplegable) y con la fase B del Plan de Pruebas v1.0 sobre la versión final. El código se congeló el 29/11 a las 03:45 (`e93c02b`); la fase B corrió en la madrugada del 29/11, las correcciones aprobadas en la 1818 dejaron la versión final `c51cfc6` (API `0.7.0`) y la regresión final pasó completa: 405 de 405 pruebas con PostgreSQL y el modelo real, Dice medio 0,8925 y el recorrido CU01 a CU06 en 26 s.

De las 13 tareas de la ampliación con plan terminamos 12: la 1817 (RU-01) quedó en la mañana del 29/11 solo preparada y se terminó ese mismo día con método alterno (RD-42: prueba interna con Fernando y evaluación heurística). La 1820 (aceptación con el Propietario) sigue sin terminar: el acta está preparada y se ensayaron los 9 casos con el equipo, pero falta la firma del Propietario. Agregamos tres trabajos sin plan: la 1826 (paridad con la versión base: inicio, pantalla del asistente, eliminar y exportar; RD-39), la actualización de la documentación técnica con lo de la ampliación (1802) y la 1818 (correcciones y regresión; RD-37).

### 12.2 Plan frente a real

| ID | Tarea | Responsable | Plan h | Real h | Desviación | Estado | Evidencia |
|---|---|---|---:|---:|---:|---|---|
| 1809 | Replanificación (RD-36) | Yimis | 0,5 | 0,5 | 0 % | Terminada (28/11) | `ciclo7_lanzamiento.md`, «Ampliación (28/11, noche)» |
| 1822 | DICOM en `.zip` | Yimis 2 h / Yeison 1,5 h | 4 | 3,5 | -13 % | Terminada | `backend/prosta_ai/pipeline/dicom.py`, `test_pipeline_dicom.py` |
| 1823 | Asistente de orientación CU06 | Juan | 3 | 2,5 | -17 % | Terminada | `POST /api/asistente`, panel del asistente |
| 1824 | Visor 3D de la ROI | Sergio | 2,5 | 2 | -20 % | Terminada | Malla de la ROI y visor con three.js |
| 1825 | Demostración desplegable | Yimis | 1,5 | 1,5 | 0 % | Terminada | `Dockerfile`, `scripts/arrancar_demo.sh`, `docs/despliegue/demo_huggingface.md` |
| 1826 | Paridad con la versión base (sin plan) | Yeison 1,5 h / Sergio 1,5 h / Juan 1 h | 0 | 4 | — | Terminada | Inicio, pantalla del asistente, eliminar y exportar (RD-39) |
| 1802 | Actualización de la documentación técnica con la ampliación (sin plan) | Yeison | 0 | 0,75 | — | Terminada | `documentacion-tecnica/` |
| 1810 | Ambiente desde cero, versiones, humo | Fernando | 1,5 | 1,5 | 0 % | Terminada (29/11) | `reports/pruebas/humo_2026-11-29.md`, `versiones_2026-11-29.txt` |
| 1811 | Preparación de herramientas de prueba | Fernando, Yeison, Sergio y Juan, 0,5 h cada uno | 2 | 2 | 0 % | Terminada | `tests/carga/locustfile.py`, `tests/e2e/recorrido.mjs`, herramientas de seguridad |
| 1812 | Seguridad | Juan | 1,5 | 1,5 | 0 % | Terminada | `reports/seguridad/seguridad_2026-11-29.md` |
| 1813 | Compatibilidad | Sergio | 1,5 | 1,5 | 0 % | Terminada, con pendientes | `reports/compatibilidad/compatibilidad_2026-11-29.md` |
| 1814–1816 | Rendimiento, carga y estrés | Fernando 3,5 h / Yeison 0,5 h | 2,5 | 4 | +60 % | Terminada | `reports/rendimiento/rendimiento_complementario_2026-11-29.md`, `carga_2026-11-29.md`, `estres_2026-11-29.md` |
| 1817 | Usabilidad RU-01 | Sergio 1 h / Juan 0,5 h | 2 | 1,5 | -25 % | Terminada con método alterno (29/11, RD-42): prueba interna con Fernando y evaluación heurística | `reports/usabilidad/` |
| 1818 | Correcciones y regresión (sin plan) | Yeison 0,75 h / Juan 0,25 h / Sergio 0,25 h / Fernando 1 h | 0 | 2,25 | — | Terminada | `reports/pruebas/regresion_2026-11-29.md`; RD-37 |
| 1820 | Aceptación con el Propietario | Fernando 0,5 h / Yimis 0,5 h | 1 | 1 | — | **No terminada**: acta preparada (Fernando) y ensayo de los 9 casos con el equipo (Yimis, 29/11); falta la firma del Propietario | `reports/pruebas/aceptacion_2026-11-29.md` |
| 1819–1821 | Informe final, T8, riesgos y decisiones, adenda, LOGT, README y etiqueta | Fernando 1,5 h / Yimis 1 h / Juan 0,5 h | 2,5 | 3 | +20 % | Terminada | `reports/pruebas/informe_final_pruebas_2026-11-29.md`, esta adenda, LOGT L17 |
| | **Total de la ampliación** | | **26** | **33** | **+27 %** | | |

| Grupo | Plan h | Real h | Desviación | Valor ganado |
|---|---:|---:|---:|---:|
| Terminadas con plan (12 tareas, con la 1817) | 25 | 25 | 0 % | 25 h |
| Sin terminar (1820) | 1 | 1 | — | 0 |
| Sin plan (1826, 1802, 1818) | 0 | 7 | — | 0 |
| **Ampliación** | **26** | **33** | **+27 %** | **25 h de 26 (96,2 %)** |

Comprobación del real: 0,5 + 3,5 + 2,5 + 2 + 1,5 + 1,5 + 2 + 1,5 + 1,5 + 4 + 1,5 + 3 = 25 h (terminadas); 1 h (1820); 4 + 0,75 + 2,25 = 7 h (sin plan); 25 + 1 + 7 = 33 h. Con el LOGT L17 la ampliación sumaba 31,5 h reales y 23 h de valor ganado (88,5 %).

Las tareas con plan quedaron en lo estimado (0 %): la repetición de la carga después de corregir D-REN-01 (1814–1816, +1,5 h) y el cierre (1819–1821, +0,5 h) se compensan con la 1822, la 1823, la 1824 y la 1817, que usaron 0,5 h menos cada una. Las 7 h de más de la ampliación son justo lo que no estaba en el plan (la 1826, la 1802 y la 1818).

**Por persona (ampliación):**

| Persona | Plan h | Real h | Desviación |
|---|---:|---:|---:|
| Yimis | 5,9 | 5,5 | -7 % |
| Juan | 6,4 | 6,75 | +5 % |
| Sergio | 5,4 | 6,75 | +25 % |
| Yeison | 3,65 | 5,5 | +51 % |
| Fernando | 4,65 | 8,5 | +83 % |
| **Equipo** | **26** | **33** | **+27 %** |

**Ciclo 7 hasta la ampliación (LOGT L18, sin la fase C ni la 1827):**

| Medida | Valor |
|---|---|
| Plan del ciclo hasta la ampliación | 56 h (30 h del plan anterior + 26 h de la ampliación) |
| Real registrado | 58,5 h: 50,5 h en tareas terminadas con plan (25,5 + 25), 1 h en la 1820 y 7 h sin plan |
| Desviación (tareas terminadas con plan) | +12 % (50,5 h frente a 45 h) |
| Valor ganado | 45 h plan de 56 (80,4 %); faltan la 1803 a la 1805 (10 h, fuera del repositorio) y la 1820 (1 h) |
| Por persona (plan en el repositorio → real; la 1802 entera para Yeison) | Yimis 10,4 → 11,5 h (+11 %), Juan 11,4 → 13,25 h (+16 %), Sergio 5,4 → 6,75 h (+25 %), Yeison 9,15 → 12 h (+31 %), Fernando 9,65 → 15 h (+55 %); equipo 46 → 58,5 h (+27 %). Las 10 h de la 1803 a la 1805 quedan fuera |

Con el LOGT L17 eran 57 h reales, 43 h de valor ganado (76,8 %) y proyecto 430 h de 443 (97,1 %). Las cifras del ciclo completo, con la fase C, están en la sección 13, y las finales, con la 1827, en la sección 14.

Ayudas: no se registraron. Las horas de las tareas compartidas son de sus responsables.

### 12.3 Fechas

| Tramo | Plan de la ampliación | Real |
|---|---|---|
| Código de la ampliación (1809, 1822 a 1826) | 28/11 por la noche | 28/11 por la noche y madrugada del 29/11; congelamiento a las 03:45 del 29/11 |
| Fase B (1810 a 1816) | 28/11 por la noche | Madrugada del 29/11, después del congelamiento |
| Correcciones y regresión (1818) | No estaba en el plan | 29/11, hasta la corrección de D-REN-01 (06:12) y la regresión sobre `c51cfc6` |
| Cierre (1819–1821) | 28/11 por la noche | 29/11 por la mañana |
| RU-01 (1817) y aceptación (1820) | 28/11 por la noche | En la mañana del 29/11, solo preparadas. Después, el 29/11: la 1817 terminada con método alterno (RD-42) y la 1820 con el ensayo de los 9 casos; falta la firma del Propietario |

La ampliación terminó la mañana del 29/11 y no la noche del 28/11, y sin RU-01 ni la aceptación; RU-01 se cerró ese mismo día con método alterno.

### 12.4 Defectos

Juan registró en el LOGD (versión D7.1) los defectos de la ampliación y de la fase B: D-034 a D-054, 21 en total. Con D-024 y D-033 del cierre documental, el ciclo 7 suma 23 defectos y 2,6 h de corrección; el proyecto, 54 defectos, con un rendimiento de revisión de 12 de 54 (22 %).

| Grupo | IDs del LOGD | Cuántos | Encontrados en | Estado |
|---|---|---:|---|---|
| Desarrollo de la ampliación | D-034 a D-040 | 7 | Pruebas de la propia tarea (6) y al ejecutar la demo (1) | Todos corregidos |
| Fase B, corregidos en la 1818 | D-041 a D-046 | 6 | Humo (H1, H2), compatibilidad (D-01 a D-03) y carga (D-REN-01) | Corregidos y verificados en la regresión |
| Fase B, aceptados como riesgo residual | D-047 a D-054 | 8 | Seguridad (D-SEG-01 a D-SEG-06) y estrés (D-EST-01, D-EST-02) | Abiertos; RT-14 a RT-18 (RD-37) |

Fase B por severidad (14 defectos, ninguno alto ni crítico):

| Severidad | Encontrados | Corregidos | Riesgo residual |
|---|---:|---:|---:|
| Media | 5 | 2 (D-043, D-046) | 3 (D-047, D-048, D-053) |
| Baja | 9 | 4 (D-041, D-042, D-044, D-045) | 5 (D-049 a D-052, D-054) |
| **Total** | **14** | **6** | **8** |

Dos defectos de la ampliación eran fugas entre usuarios (D-036 en el asistente y D-040 en exportar) y los encontraron las pruebas de la propia tarea antes de congelar; la verificación de aislamiento de la fase B (1812) ya no encontró ninguna.

### 12.5 Criterios

| Criterio | Resultado |
|---|---|
| Alcance de RD-36: DICOM, CU06, visor 3D y demostración | Cumplido; DICOM probado con series sintéticas y zip slip rechazado (CP-SEG-06) |
| Fase B completa sobre la versión final | Cumplido en humo, regresión, seguridad, rendimiento, carga y estrés; compatibilidad con Edge, Windows con WSL2, WebKit y PostgreSQL 16 pendientes; RU-01 y aceptación sin hacer |
| Defectos: solo se corrige lo que impide la demostración, con la aprobación de Yimis (RD-27, RD-37) | Cumplido: 6 corregidos con aprobación y 8 aceptados como riesgo residual |
| Cierre con `v0.7-ciclo7` y el informe final de pruebas | Informe final escrito (`informe_final_pruebas_2026-11-29.md`); la etiqueta la crea Yimis en el merge `desarrollo` → `main` |
| Acta, sección 3.2 (producto) | Según las pruebas: P1 flujo completo, P3 Dice ≥ 0,80, P4 ≤ 120 s y P5 aviso, cumplidos; P6 sin datos personales, cumplido con observación (la revisión de la base de la versión final no tiene informe aparte); P2 requisitos con evidencia, no cumplido del todo por RU-01. La aceptación la da el Propietario y está pendiente (`aceptacion_2026-11-29.md`) |

### 12.6 Qué funcionó

- Congelamos el código antes de empezar la fase B y probamos siempre una versión con su commit. Cada informe dice sobre qué versión se hizo, así que se ve qué se repitió después de cada corrección y qué no.
- Las pruebas de carga encontraron un defecto que ninguna prueba unitaria podía mostrar (D-REN-01: la carga bloqueaba toda la API). Se corrigió esa misma madrugada y la segunda corrida lo confirmó con las mismas condiciones.
- Las pruebas de cada tarea de la ampliación encontraron las dos fugas entre usuarios (D-036, D-040) antes de congelar.
- La regla de la 1818 (corregir solo lo que impide la demostración, con la aprobación de Yimis) evitó tocar dependencias a última hora: starlette y python-multipart quedaron como riesgo residual en lugar de una actualización sin tiempo para la regresión.
- Las tareas con plan quedaron en 0 % (con la 1817 terminada; +2 % con el LOGT L17): estimamos bien lo que planeamos.

### 12.7 Qué no funcionó

- **RU-01 otra vez sin personas.** La ampliación lo ponía en la fase B, pero a esa hora no había participantes. Quedó preparado y sin hacer, igual que en el cierre documental; el 29/11 se cerró con método alterno (RD-42), sin las sesiones con participantes.
- **La aceptación con el docente no cabía en una noche.** La pusimos en el plan de la ampliación con 1 h, aunque depende de una reunión con el Propietario que no podíamos fijar nosotros.
- **Trabajo sin plan.** La 1826 (4 h) se agregó en la noche y la 1818 no tenía horas aunque el plan ya decía que habría correcciones. Entre las dos y la actualización de la 1802 son 7 h sin plan, el 21 % del real de la ampliación (7 de 33 h).
- **La ampliación terminó al día siguiente.** Todo estaba planeado para la noche del 28/11 y la fase B y el cierre se hicieron en la madrugada y la mañana del 29/11.
- **Un solo equipo para todo.** Edge, Windows con WSL2, WebKit y PostgreSQL 16 no se pudieron probar, y Locust corrió en el mismo equipo que la API (RP-06).
- **No todo se repitió sobre la versión final.** La corrección de D-REN-01 llegó después de la seguridad, la compatibilidad, CP-CAR-03 y el estrés, que quedaron medidos sobre versiones anteriores.

### 12.8 Pendientes, a cargo del equipo

| Pendiente | Dónde está preparado |
|---|---|
| Sesiones de RU-01 con 5 participantes (1817) | `reports/usabilidad/guion_usabilidad.md`, `cuestionario_SUS.md`, `usabilidad_2026-11-29.md` |
| Revisión de aceptación y demostración con el Propietario (1820) | `reports/pruebas/aceptacion_2026-11-29.md` |
| CP-COM-02 (Edge), CP-COM-03 (Windows 11 con WSL2), WebKit y PostgreSQL 16 | `reports/compatibilidad/compatibilidad_2026-11-29.md`, «Pendientes» |
| Repetir sobre `c51cfc6` la seguridad, la revisión de la base sin datos personales, CP-CAR-03, el estrés y Firefox | Los mismos informes, con los mismos comandos |
| Riesgos residuales D-047 a D-054 | RT-14 a RT-18 en `docs/gestion/cierre/riesgos_residuales.md` (v1.3) |
| Entregables 1803, 1804 y 1805 | Fuera del repositorio, a cargo de Yimis |

Los pendientes de esta tabla se trabajaron el 29/11 en la fase C (sección 13). Con la 1817 terminada, el valor ganado del ciclo hasta la ampliación queda en 45 h de 56; con la 1820 terminada y la entrega de la 1803 a la 1805 registrada llegaría a 56 h de 56 (64 h de 64 con la fase C).

### 12.9 Lecciones

1. Una prueba con personas no se planea para la misma noche en que se escribe el guion. Si volvemos a tener una, fijamos primero a los participantes y la fecha, y solo entonces la ponemos en el plan.
2. Lo que depende de otra persona, como la aceptación del docente, lo ponemos en el plan con la fecha que esa persona confirme, no con la nuestra.
3. Si el plan ya dice que habrá correcciones, les damos horas desde el principio. La 1818 se veía venir.
4. Las pruebas de carga sirven aunque la demostración sea de un solo usuario: encontramos un bloqueo que afectaba a todos. Las hacemos antes del congelamiento cuando sea posible, para tener tiempo de repetir lo demás después de corregir.
5. Después de la última corrección repetimos todas las pruebas que tocan lo corregido, no solo la regresión. Si no alcanza el tiempo, lo decimos en el informe como hicimos aquí.
6. Antes de una fase de compatibilidad revisamos qué navegadores, sistemas y bases tenemos de verdad, y pedimos a tiempo el equipo que falte.
7. Medimos contra el plan de la ampliación por separado del plan anterior; así se ve que lo planeado salió en 0 % (+2 % con el LOGT L17) y que el exceso vino de lo que no planeamos.

*Las horas de la adenda son las del LOGT L18 (escrita con el L17); los defectos, los del LOGD D7.1 (rama `analista/juan-riascos`); las decisiones RD-37 a RD-39 y los riesgos RT-14 a RT-18, los de las versiones 1.3 del registro de decisiones y de los riesgos residuales (misma rama). Los resultados de las pruebas, los de los informes de la fase B citados en cada fila.*

## 13. Adenda: fase C del Plan de Pruebas (29/11, después del cierre)

Los pendientes de la sección 12.8 se resolvieron el mismo 29/11 en la fase C (RD-40), sobre `v0.7-ciclo7`: Edge 158,
WebKit 27.2 y PostgreSQL 16.16 pasan; la seguridad, la carga y el estrés se repitieron sobre la versión final; CP-REG-02
pasa con observación; RU-01 se cerró con método alterno (RD-42); Windows 11 con WSL2 no se ejecutó (RD-41). Se
encontraron D-055 a D-061 (6 corregidos, D-057 aceptado) y la versión pasó a 0.7.1. Solo queda la firma del
Propietario en el acta. Detalle en `reports/pruebas/informe_fase_c_2026-11-29.md`; horas en el LOGT L18.

| Medida | Valor (LOGT L18) |
|---|---|
| Fase C | Plan 8 h (C1 a C4), real 9,25 h (+16 %): 6,25 h en C1 a C4 (-22 %) y 3 h sin plan (correcciones y versión 0.7.1, 1 h; informe y documentos, 2 h) |
| Fase C por persona (plan → real) | Yimis 1 → 1 h, Juan 0,75 → 1,5 h, Sergio 1,5 → 1,75 h, Yeison 2,75 → 1,75 h, Fernando 2 → 3,25 h |
| Plan del ciclo 7 | 64 h (56 h + 8 h de la fase C) |
| Real del ciclo 7 | 67,75 h: 56,75 h en tareas terminadas con plan (+7 % frente a 53 h), 1 h en la 1820 y 10 h sin plan |
| Valor ganado del ciclo 7 | 53 h plan de 64 (82,8 %); faltan la 1803 a la 1805 (10 h) y la 1820 (1 h) |
| Proyecto | 440 h plan ganadas de 451 (97,6 %); tareas terminadas: plan 440 h, real 491,75 h (+12 %); real total 502,75 h |

El mismo 29/11 la 1817 suma 1 h (Sergio 0,5 h y Juan 0,5 h) y la 1820 0,5 h de Yimis (sección 12). Las cifras de después de la fase C están en la sección 14.

## 14. Adenda: después de la fase C (RD-43)

**Fecha de la adenda:** 29/11/2026 · **Autor:** Fernando José Angulo Núñez (Gerente de planeación). Horas del LOGT L19.

Después de la fase C y de la etiqueta `v0.7.1`, el mismo 29/11 integramos tres trabajos dentro de `v0.7.1`:

- El rediseño de la interfaz igual a las pantallas originales (`docs/ejecucion/assets/pantallas`), con animaciones (`2dcdcf7`, `65d5b1a`, `4db4fa5`, Sergio; PR #119).
- El visor 3D que ubica la malla de la ROI dentro del volumen con un corte axial navegable (`616d75d`, Sergio). La malla de la API (`GET .../malla`) devuelve también `"volumen": {"forma", "afin"}`; se actualizó la sección 4.14 de `contrato_api.md` y hay pruebas nuevas en `backend/tests/api/test_malla.py` (407 pruebas en total).
- D-062 (`aadd413`, Yimis): con el acceso fuera del marco, el indicador de la API pedía `/api/salud` al entrar y WebKit registraba un error de consola al cancelarse; ahora espera 600 ms y se cancela al salir.

Después de la etiqueta, que no se cambia, entraron el logo con el emblema en alta resolución y el favicon.ico solo con el emblema (`9cb9b55`) y tres ajustes de las animaciones: al entrar solo se mueven las barras (`745c710`); la barra de avance y las etapas quedan fijas al procesar y vuelve el control de opacidad de la ROI (`d2f27d1`); en cola solo se mueve el relleno (`1134571`), todos de Sergio (PR #123 a #125). `desarrollo` → `main` con el PR #126 (`73e5b9c`). La versión de la aplicación sigue en 0.7.1 (no hay 0.7.2) y el backend no cambia después de `v0.7.1`.

**Decisión.** RD-43 (29/11, decide Yimis como Director): se acepta integrar en la 0.7.1 el rediseño, el visor 3D en el volumen (con el cambio de la malla en el backend, después del congelamiento RD-27) y D-062, y después el logo y los ajustes de animación, porque no cambian el flujo ni los criterios. Condición: compilación y recorrido en verde y pruebas del backend en verde (407). El registro de decisiones llega a 43 decisiones.

**Verificación final sobre `73e5b9c`:** `npm run build` limpio; recorrido de 16 pasos con el modelo real a 1366×768: 16 de 16 pasos en Chromium 159, Firefox 159 y WebKit 27.2, sin errores de consola (WebKit ya sin el de D-062); Edge no se repitió porque el ejecutable usado en la fase C ya no estaba en el equipo. Pruebas: 407 de 407 (366 del backend con PostgreSQL 18 y el modelo real, y 41 de `tests/`).

**Defectos.** El LOGD pasa a D7.4: D-062 cambia su tarea de la 1818 a la 1827 y su commit a `aadd413`. El proyecto sigue con 62 defectos.

**Horas (tarea 1827, sin plan, 29/11):**

| Bloque | Quién | Real h |
|---|---|---:|
| Rediseño de la interfaz según las pantallas originales, con animaciones | Sergio | 3 |
| Visor 3D con la ROI dentro del volumen (malla con «volumen», contrato y pruebas) | Sergio 1 · Yeison 0,5 | 1,5 |
| Logo, favicon y ajustes de las animaciones y de la opacidad | Sergio | 1 |
| D-062 (consulta de salud en WebKit) | Yimis | 0,25 |
| Revisión e integración de los PR #119 a #126 y verificación (compilación y recorrido) | Yimis 0,5 · Fernando 0,5 | 1 |
| Corrección de la documentación (L19, RD-43, T10, informes) | Fernando 0,75 · Juan 0,75 · Yimis 0,5 · Yeison 0,25 | 2,25 |
| **Total 1827** | | **9** |

Por persona: Sergio 5 h, Yimis 1,25 h, Fernando 1,25 h, Juan 0,75 h y Yeison 0,75 h (5 + 1,25 + 1,25 + 0,75 + 0,75 = 9 h).

**Cifras finales del ciclo 7 y del proyecto (LOGT L19):**

| Medida | Valor |
|---|---|
| Plan del ciclo 7 | 64 h, sin cambio (la 1827 no tiene plan) |
| Real del ciclo 7 | 67,75 h → 76,75 h: 56,75 h en tareas terminadas con plan, 1 h en la 1820 y 19 h sin plan (10 h → 19 h) |
| Desviación (tareas terminadas con plan) | +7 %, sin cambio (56,75 h frente a 53 h) |
| Valor ganado del ciclo 7 | 53 h plan de 64 (82,8 %), sin cambio |
| Por persona (plan en el repositorio → real) | Yimis 11,4 → 13,75 h, Juan 12,15 → 15,5 h, Sergio 6,9 → 13,5 h, Yeison 11,9 → 14,5 h, Fernando 11,65 → 19,5 h; equipo 54 → 76,75 h. Las 10 h de la 1803 a la 1805 quedan fuera |
| Proyecto | 440 h plan ganadas de 451 (97,6 %); tareas terminadas con plan: plan 440 h, real 491,75 h (+12 %), sin cambio; real total con la 1820 y lo sin plan: 502,75 h → 511,75 h |

**Qué aprendimos.** Lo que se integra después de una etiqueta de cierre, aunque no cambie el flujo, necesita su decisión, su tarea en el LOGT y la misma verificación que la versión etiquetada. La 1827 son 9 h sin plan, el 12 % del real del ciclo 7 (9 de 76,75 h), y Sergio puso 5 de ellas.

## 15. Adenda: cierre del valor ganado (LOGT L20)

**Fecha de la adenda:** 29/11/2026 · **Autor:** Yimis Buenaventura (Director del proyecto, Líder TSP). Horas del LOGT L20.

Yimis registra la entrega de los entregables de cierre que se hacen fuera del repositorio, como preveía la sección 12.8: la 1803 (acta de aceptación), la 1804 (Informe de Fin de Proyecto) y la 1805 (lecciones aprendidas). La 1820 queda terminada en la parte del equipo: el acta está preparada y los 9 casos de aceptación están ensayados. La firma del Propietario es su decisión de aceptación y no es trabajo del equipo.

| Indicador | Antes (L19) | Al cierre (L20) |
|---|---|---|
| Valor ganado del ciclo 7 | 53 h plan de 64 (82,8 %) | 64 h plan de 64 (100 %) |
| Valor ganado del proyecto | 440 h plan de 451 (97,6 %) | 451 h plan de 451 (100 %) |
| Horas reales del ciclo 7 | 76,75 h | 76,75 h (sin cambio; las horas de la 1803 a la 1805 no se registran en el repositorio) |
| Desviación en tareas terminadas con plan | ciclo 7 +7 %, proyecto +12 % | sin cambio (la 1820 tiene 0 %) |

Con esto el desarrollo del proyecto queda al 100 % y listo para la entrega. Solo queda la firma del Propietario en el acta de aceptación.

*Uso académico y experimental. Los resultados de Prosta-AI no son un diagnóstico, no sustituyen la valoración de un profesional de la salud y la aplicación no es un dispositivo médico.*

*Las horas plan son las del lanzamiento con la replanificación del 27/11 (`ciclo7_lanzamiento.md`); las reales, las del LOGT (`LOGT_registro_tiempos.md`, versión L15, en las secciones 1 a 11; L18 en las secciones 12 y 13 y L19 en la 14). Los defectos, los del LOGD versión D6.4. La revisión de calidad, los riesgos residuales v1.1, el registro de decisiones v1.1 y la trazabilidad T7 se leyeron en las ramas de Juan y de Yimis.*
