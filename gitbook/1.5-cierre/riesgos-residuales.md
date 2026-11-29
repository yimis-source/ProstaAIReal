# Riesgos residuales

Estado de cada riesgo al cierre y lo que queda como riesgo residual en la versión entregada, con su evidencia, su respuesta y su responsable. Es parte del Entregable 8 (documentación final).

## Ficha

| Campo | Detalle |
|---|---|
| Paquete EDT | 1.5 (cierre: documentación completa) |
| Fecha y versión | Versión 1.3 del 29/11/2026, al cierre del ciclo 7 ampliado (la 1.1 era del 27/11 y la 1.0 del 26/11); tareas 1801 y 1819 del ciclo 7 |
| Autor | Juan David Riascos Erazo (Analista, Monitoreo y control; Gerente de calidad y proceso) |
| Formato | Markdown en el repositorio |

## Contenido principal

* **Qué cubre:** los 8 riesgos del Acta (sección 3.8), los 6 riesgos nuevos del análisis de impacto del 24/11 (9 a 14) y 13 riesgos técnicos que se ven en el código (RT-01 a RT-13): 27 en total. La versión 1.1 agrega RT-13 con las observaciones de RA-01.
* **Estados:** cerrado, mitigado, abierto o aceptado; P, I y NR con la escala del Acta.
* **Resumen de la versión 1.3:** 33 riesgos (8 del Acta, 6 del análisis de impacto y RT-01 a RT-19): 9 cerrados, 12 mitigados, 2 abiertos (12, aceptación con el Propietario; RT-08, sesiones de RU-01) y 10 aceptados.
* **Resumen de la versión 1.1:** 6 cerrados, 8 mitigados, 2 abiertos y 11 aceptados. Siguen abiertos solo el 10 (hallazgos medios de la revisión de la documentación) y el 12 (respuesta del Propietario del Proyecto). En la versión 1.0 eran 26: 2 cerrados, 4 mitigados, 11 abiertos y 9 aceptados.
* **Aceptados en la versión 1.1:** inferencia en CPU, procesamiento en el mismo proceso del backend, métricas de 5 casos, solo NIfTI, CU06 y visor 3D fuera, sin pruebas automatizadas de la interfaz, RU-01 no realizada, configuración de desarrollo, límites del modelo, licencias heredadas y el entorno no bloqueado que observó RA-01 (RT-13).
* **Revisión al congelar el código:** las 11 filas que la versión 1.0 marcaba «se revisa al congelar el código» tienen su resultado en la sección 6: RR-01 se cumple (máximo de 24,0 s de punta a punta), CU05 terminado, DICOM fuera, D-006 cerrado y RA-01 cumplido con observaciones.
* **RU-01:** en la versión 1.1 la prueba con usuarios no se había hecho y quedó como riesgo residual aceptado (RT-08). Con la ampliación del ciclo 7 (RD-36) está preparada (guion, cuestionario SUS y plantilla) y las sesiones con personas siguen pendientes, así que RT-08 sigue vigente hasta registrarlas (ver la [trazabilidad](../1.4-monitoreo-y-control/trazabilidad-t6.md)).
* **Fase B (versión 1.3):** las pruebas del 29/11 dejan riesgos residuales nuevos, aceptados en la tarea 1818: intentos de acceso sin límite (RT-14), dependencias con avisos de DoS de severidad media (RT-15), trabajo en curso colgado si se cae PostgreSQL (RT-16), memoria alta con muchas subidas grandes rechazadas (RT-17), cabeceras de seguridad y `/docs` en la demostración (RT-18) y la demostración pública (RT-19, Space privado recomendado).
* **Resueltos por la ampliación:** las observaciones de RA-01 (RT-13: `uv.lock` versionado, `[build-system]` y `VITE_API_URL`), solo NIfTI (DICOM en `.zip`) y CU06 y el visor 3D fuera (entraron).
* **Relación:** las decisiones que originan estos riesgos están en el [Registro de decisiones](registro-de-decisiones.md).

## Documento original

* [Riesgos residuales al cierre (Markdown)](../carpeta-docs.md) — `docs/gestion/cierre/riesgos_residuales.md`
