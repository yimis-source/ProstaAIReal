# Riesgos residuales

Estado de cada riesgo al cierre y lo que queda como riesgo residual en la versión entregada, con su evidencia, su respuesta y su responsable. Es parte del Entregable 8 (documentación final).

## Ficha

| Campo | Detalle |
|---|---|
| Paquete EDT | 1.5 (cierre: documentación completa) |
| Fecha y versión | Versión 1.0 del 26/11/2026, con corte el 26/11 por la mañana; tarea 1801 del ciclo 7 |
| Autor | Juan David Riascos Erazo (Analista, Monitoreo y control; Gerente de calidad y proceso) |
| Formato | Markdown en el repositorio |

## Contenido principal

* **Qué cubre:** los 8 riesgos del Acta (sección 3.8), los 6 riesgos nuevos del análisis de impacto del 24/11 (9 a 14) y 12 riesgos técnicos que ya se ven en el código (RT-01 a RT-12): 26 en total.
* **Estados:** cerrado, mitigado, abierto o aceptado; P, I y NR con la escala del Acta.
* **Resumen de la versión 1.0:** 2 cerrados (datos y fuga entre particiones), 4 mitigados, 11 abiertos y 9 aceptados.
* **Aceptados en la versión entregada:** inferencia en CPU, métricas de 5 casos, solo NIfTI, CU06 y visor 3D fuera, sin pruebas automatizadas de la interfaz, configuración de desarrollo, límites del modelo y licencias heredadas.
* **Revisión al congelar el código:** 11 filas llevan la marca «se revisa al congelar el código» (27/11); su resultado pasa a la versión 1.1 (pendiente del ciclo 7, según el postmortem del ciclo 6).
* **RU-01:** la prueba con usuarios no se hizo y queda como riesgo residual (RT-08), como registra la [trazabilidad T6](../1.4-monitoreo-y-control/trazabilidad-t6.md).
* **Relación:** las decisiones que originan estos riesgos están en el [Registro de decisiones](registro-de-decisiones.md).

## Documento original

* [Riesgos residuales al cierre (Markdown)](../carpeta-docs.md) — `docs/gestion/cierre/riesgos_residuales.md`
