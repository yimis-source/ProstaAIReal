# Replanificación de los ciclos 6 y 7

Control de cambios por el adelanto de la entrega final al 28/11/2026: análisis de impacto del recorte, requisito por requisito, e informe al Propietario del Proyecto para su aprobación.

## Ficha

| Campo | Detalle |
|---|---|
| Paquete EDT | 1.4.2 (control de cambios y análisis de impacto) |
| Fecha y versión | 24/11/2026; análisis de impacto versión 1.2 (tarea 1701) |
| Autor | Juan David Riascos Erazo (Analista, Monitoreo y control); aprueba Yimis Buenaventura (Director de Proyecto) |
| Formato | Markdown en el repositorio (dos documentos) |

## Contenido principal

* **El cambio:** el ciclo 6 pasa del 26/11–02/12 al 24/11–27/11 (H008 al 27/11) y el ciclo 7 del 03/12–09/12 al 25/11–28/11, en paralelo (H009 al 28/11). El 27/11 el lanzamiento del ciclo 7 adelantó H009 al 27/11.
* **Punto de partida al 24/11:** pipeline probado (Dice 0,8925 ± 0,0340 en los 5 casos de prueba) y sin aplicación web.
* **Decisión por requisito:** cada uno de los 39 requisitos de la SRS queda como «se hace», «se mantiene», «condicionado» o «sale», con su prioridad MoSCoW.
* **Se hace:** CU01 a CU04, la persistencia sin datos personales (RB-01, RB-02) y RR-01 por la API. RF-05 se agrega a la carga porque es Must.
* **Condicionado:** CU05 (RF-19) y la carga de DICOM, con un punto de decisión el 26/11 al mediodía. CU05 entró; DICOM no.
* **Sale:** CU06 (RF-20 a RF-22, Could) y el visor 3D, que no es requisito de la SRS.
* **Calidad reducida:** RU-01 queda en una prueba corta, que al final no se hizo, y no hay pruebas automatizadas de la interfaz.
* **Informe al Propietario:** qué cambia, por qué se recorta, qué se entrega el 28/11, qué queda condicionado o fuera y el efecto en los criterios de aceptación del Acta. Su respuesta no está registrada en el repositorio.
* **Después del cierre del 28/11:** la ampliación del ciclo 7 de esa noche (RD-36) volvió a meter DICOM, CU06 y el visor 3D, y dejó RU-01 preparada para hacerse con personas; ver [Lanzamientos y postmortems](ciclos-tsp.md).
* **Seguimiento:** el resultado del recorte se mide en la [trazabilidad T6, T7 y T8](trazabilidad-t6.md) y en el [postmortem del ciclo 6](ciclos-tsp.md); los riesgos que deja están en [Riesgos residuales](../1.5-cierre/riesgos-residuales.md).

## Documento original

* [Análisis de impacto del recorte (Markdown)](../carpeta-docs.md) — `docs/gestion/replanificacion/impacto_ciclo6.md`
* [Informe al Propietario del Proyecto (Markdown)](../carpeta-docs.md) — `docs/gestion/replanificacion/informe_docente_ciclo6.md`
