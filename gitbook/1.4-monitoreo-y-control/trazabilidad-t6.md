# Matriz de trazabilidad de implementación (T6 y T7)

Relaciona cada requisito de la SRS con su caso de uso, la tarea que lo implementa, la evidencia en el repositorio, la prueba y el estado. La versión T6 es la foto al congelar el código del ciclo 6; la T7, la foto final al cierre del ciclo 7.

## Ficha

| Campo | Detalle |
|---|---|
| Paquete EDT | 1.4.1 (artefacto de trazabilidad de los artefactos de control TSP) |
| Fecha y versión | Versión T7 del 27/11/2026 (cierre del ciclo 7, tarea 1808), sobre la T6 del mismo día (congelamiento del código, `v0.6-ciclo6`, tarea 1716) |
| Responsable | Yimis Buenaventura (Trazabilidad) |
| Formato | Markdown en el repositorio |

## Contenido principal

* **Cobertura:** los 39 requisitos de la SRS (T5 traía solo los 16 con evidencia), con la columna de caso de uso y el número de la matriz de requisitos.
* **Evidencia del ciclo 6:** API en FastAPI, PostgreSQL con migraciones, almacenamiento en disco, procesamiento en segundo plano, interfaz en React (Vite) e historial (CU05).
* **Resumen por prioridad (T7):** de los 29 Must, 27 implementados y 2 parcialmente (RF-02 y RF-03, sin DICOM); de los 7 Should, 5 implementados, RA-01 cumplido con observaciones y RU-01 no realizada; los 3 Could (CU06) fuera de alcance.
* **Por caso de uso:** CU01, CU03, CU04 y CU05 completos; CU02 completo con NIfTI y sin DICOM; CU06 fuera.
* **Cambios de T6 a T7:** RA-01 pasa de «del ciclo 7» a cumplido con observaciones, con el informe de reproducibilidad desde un clon limpio (241 pruebas en verde; transitivas sin fijar y proxy de Vite fijo en el puerto 8000); RU-01 pasa de pendiente a no realizada (riesgo residual RT-08); lo que T6 citaba por rama y commit sin PR ya está en `desarrollo` con los PR #101, #102, #104 y #105.
* **Alcance excluido y no realizado:** CU06, visor 3D, DICOM y RU-01, cada uno con su decisión, su evidencia y el riesgo residual que deja.
* **Evidencias de rendimiento y métricas:** RR-01 se cumple por la API (máximo de 24,0 s de punta a punta frente a 120 s) y RF-24 con el Dice de 0,8925 del ciclo 5 (ver [Evaluación del modelo, rendimiento y reproducibilidad](../1.3-ejecucion/evaluacion-y-rendimiento.md)).
* **Notas:** D-006 queda cerrado; RA-01 probó la misma combinación de ramas que hoy es `desarrollo`.
* **Versiones anteriores:** la matriz de requisitos de la planeación es la [Matriz de trazabilidad de requisitos](../1.2-planeacion/matriz-de-trazabilidad.md).

## Documento original

* [Matriz de trazabilidad de implementación T7 (Markdown)](../carpeta-docs.md) — `docs/gestion/trazabilidad.md`
