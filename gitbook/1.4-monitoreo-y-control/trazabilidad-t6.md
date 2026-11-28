# Matriz de trazabilidad de implementación (T6)

Relaciona cada requisito de la SRS con su caso de uso, la tarea que lo implementa, la evidencia en el repositorio, la prueba y el estado, al congelar el código del ciclo 6.

## Ficha

| Campo | Detalle |
|---|---|
| Paquete EDT | 1.4.1 (artefacto de trazabilidad de los artefactos de control TSP) |
| Fecha y versión | Versión T6 del 27/11/2026 (congelamiento del código, `v0.6-ciclo6`); tarea 1716 |
| Responsable | Yimis Buenaventura (Trazabilidad) |
| Formato | Markdown en el repositorio |

## Contenido principal

* **Cobertura:** los 39 requisitos de la SRS (T5 traía solo los 16 con evidencia), con la columna de caso de uso y el número de la matriz de requisitos.
* **Evidencia nueva del ciclo 6:** API en FastAPI, PostgreSQL con migraciones, almacenamiento en disco, procesamiento en segundo plano, interfaz en React (Vite) e historial (CU05).
* **Resumen por prioridad:** de los 29 Must, 27 implementados y 2 parcialmente (RF-02 y RF-03, sin DICOM); de los 7 Should, 5 implementados, RU-01 pendiente y RA-01 del ciclo 7; los 3 Could (CU06) fuera de alcance.
* **Por caso de uso:** CU01, CU03, CU04 y CU05 completos; CU02 completo con NIfTI y sin DICOM; CU06 fuera.
* **Alcance excluido y pendiente:** CU06, visor 3D, DICOM y RU-01, cada uno con su decisión, su evidencia y el riesgo residual que deja.
* **Evidencias de rendimiento y métricas:** RR-01 se cumple por la API (máximo de 24,0 s de punta a punta frente a 120 s) y RF-24 con el Dice de 0,8925 del ciclo 5 (ver [Evaluación del modelo y rendimiento](../1.3-ejecucion/evaluacion-y-rendimiento.md)).
* **Notas:** D-006 queda cerrado; las ramas del 27/11 se citan por rama y commit mientras no tienen PR.
* **Versiones anteriores:** la matriz de requisitos de la planeación es la [Matriz de trazabilidad de requisitos](../1.2-planeacion/matriz-de-trazabilidad.md).

## Documento original

* [Matriz de trazabilidad de implementación T6 (Markdown)](../carpeta-docs.md) — `docs/gestion/trazabilidad.md`
