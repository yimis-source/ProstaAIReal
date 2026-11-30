# Matriz de trazabilidad de implementación (T6 a T10)

Relaciona cada requisito de la SRS con su caso de uso, la tarea que lo implementa, la evidencia en el repositorio, la prueba y el estado. La versión T6 es la foto al congelar el código del ciclo 6; la T7, la del cierre documental del 28/11, la T8, la foto final del ciclo 7 ampliado, con cada caso de la fase B de pruebas enlazado a su requisito y a su informe, la T9, la de la fase C del Plan de Pruebas (RD-40), y la T10, la de lo integrado en la 0.7.1 después de la fase C (RD-43).

## Ficha

| Campo | Detalle |
|---|---|
| Paquete EDT | 1.4.1 (artefacto de trazabilidad de los artefactos de control TSP) |
| Fecha y versión | Versión T10 del 29/11/2026 (después de la fase C, RD-43, sobre `73e5b9c`, versión 0.7.1), sobre la T9 del mismo día (fase C del Plan de Pruebas), la T8 del mismo día (cierre del ciclo 7 ampliado, tarea 1819), la T7 del 28/11 (tarea 1808) y la T6 del 27/11 (congelamiento del código, `v0.6-ciclo6`, tarea 1716) |
| Responsable | Yimis Buenaventura (Trazabilidad) |
| Formato | Markdown en el repositorio |

## Contenido principal

* **Cobertura:** los 39 requisitos de la SRS, con la columna de caso de uso y el número de la matriz de requisitos.
* **Resumen por prioridad (T10, sin cambios desde T9):** los 29 Must implementados (RF-02 y RF-03 ya con DICOM); de los 7 Should, 5 implementados, RA-01 cumplido y RU-01 cumplido con método alterno (RD-42); los 3 Could (CU06) implementados.
* **Por caso de uso:** CU00 a CU06 completos; el visor 3D se agrega a CU04 aunque la SRS no lo pide y, desde la 0.7.1, ubica la ROI dentro del volumen con un corte axial.
* **Evidencia de la ampliación:** DICOM en `.zip` convertido a NIfTI sin metadatos, asistente por reglas con filtro clínico y proveedor LLM local opcional, malla y visor 3D, eliminar y exportar, inicio CU00, demostración en un contenedor y entorno bloqueado. Como al redactar T8 nada de eso está en `desarrollo`, se cita por rama y commit.
* **Casos de la fase B:** una tabla con cada caso (regresión, rendimiento, carga, estrés, seguridad, compatibilidad, usabilidad y aceptación), sus requisitos, la versión probada, el resultado y el informe; y otra con los defectos de la fase B y su estado (ver [Pruebas de la fase B](../1.3-ejecucion/pruebas-fase-b.md)).
* **Casos de la fase C:** una tabla con cada caso de la fase C, sus requisitos, el resultado y el informe; los defectos D-055 a D-061 y el conteo final de los 79 casos (ver [Pruebas de la fase C](../1.3-ejecucion/pruebas-fase-c.md)).
* **Pendiente:** la firma del Propietario del Proyecto en la aceptación y crear el Space de la [demostración](../1.3-ejecucion/demostracion.md). Windows 11 con WSL2 no se ejecutó (RD-41).
* **Cambios de T9 a T10:** RF-13 y RF-14 citan el comparador con dos visores sincronizados y el visor 3D en el volumen (la malla devuelve `volumen`, contrato 4.14); D-062 corregido (62 defectos en el LOGD); 407 pruebas del backend; recorrido final sobre `73e5b9c`: 16 de 16 pasos en Chromium 159, Firefox 159 y WebKit 27.2, sin errores de consola (WebKit ya sin el de D-062); Edge no se repitió porque el ejecutable usado en la fase C ya no estaba en el equipo. Pruebas: 407 de 407 (366 del backend con PostgreSQL 18 y el modelo real, y 41 de `tests/`).
* **Cambios de T8 a T9:** RU-01 cumplido con método alterno; Edge, WebKit, PostgreSQL 16 y Python 3.11 en RC-06 y RA-01; seguridad, carga y estrés repetidos; CP-REG-02 ejecutado; versión 0.7.1.
* **Cambios de T7 a T8:** RF-02 y RF-03 completos, RF-20 a RF-22 implementados, RA-01 cumplido y RU-01 preparada; RR-01 también se cumple con 5 usuarios a la vez; 405 pruebas en lugar de 241.
* **Versiones anteriores:** T7 traía 27 Must completos y 2 sin DICOM, RA-01 con observaciones, RU-01 no realizada y CU06 fuera. La matriz de requisitos de la planeación es la [Matriz de trazabilidad de requisitos](../1.2-planeacion/matriz-de-trazabilidad.md).

## Documento original

* [Matriz de trazabilidad de implementación T10 (Markdown)](../carpeta-docs.md) — `docs/gestion/trazabilidad.md`
