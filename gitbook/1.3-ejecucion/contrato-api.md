# Contrato de la API

Define las rutas, los formatos, los estados y los errores de la API web antes de programar, para que la API y la interfaz avanzaran en paralelo durante el ciclo 6.

## Ficha

| Campo | Detalle |
|---|---|
| Paquete EDT | 1.3.3 (construcción: desarrollo web e integración) |
| Fecha y versión | 24/11/2026; versión de la API 0.6.0 (0.7.0 en el ciclo 7) |
| Autor | Fernando José Angulo Núñez (Tester, Gerente de planeación); tarea 1700 |
| Formato | Markdown en el repositorio |

## Contenido principal

* **Regla de cambio:** quien necesite cambiar una ruta, un código o un campo lo cambia primero en el contrato, dentro de su PR, y avisa a quien consume la ruta. Las pruebas de integración (1708 y 1715) se escriben contra este documento.
* **Reglas generales:** prefijo `/api`, JSON en UTF-8 (salvo la carga, `multipart/form-data`, y los cortes, `image/png`), campos en español, fechas ISO 8601, Dice e IoU entre 0 y 1 o `null` sin máscara de referencia, autenticación con token en todas las rutas menos `/api/salud` y las de acceso, y cada usuario solo ve sus estudios.
* **Formato de error:** un solo cuerpo `{"detalle": "..."}` con un mensaje en español que la interfaz muestra tal cual.
* **Estados:** el estudio queda `admitido` o `no compatible`; el trabajo pasa de `pendiente` a `en proceso` y termina `completado` o `fallido`.
* **Etapas del trabajo:** control de calidad, preparación, segmentación, ROI y evaluación, en ese orden; si una falla, el trabajo trae la etapa fallida y el mensaje (RF-08).
* **Rutas:** salud; verificación del alias y acceso (CU01); carga y detalle del estudio, con NIfTI o DICOM en `.zip` (CU02); procesar y estado del trabajo (CU03); resultado, cortes con capa de imagen o de máscara, malla 3D de la ROI y exportación del resultado en `.zip` (CU04); lista de estudios del usuario y eliminación de un estudio (CU05); asistente de orientación (CU06).
* **Ampliación del ciclo 7:** el asistente, el borrado, la exportación, la malla del visor 3D y DICOM quedaron fuera del contrato con el recorte del 24/11 y entraron con la ampliación de la noche del 28/11 (RD-36); el contrato los agrega en las secciones 4.11 a 4.14 y en la carga. Desde la 0.7.1 (29/11, RD-43), la malla de 4.14 devuelve también `"volumen": {"forma", "afin"}` (forma en vóxeles y afín RAS del volumen completo), con la que el visor 3D ubica los cortes junto a la ROI (ver [Replanificación de los ciclos 6 y 7](../1.4-monitoreo-y-control/replanificacion-ciclos-6-y-7.md)).
* **Uso posterior:** la [matriz de trazabilidad](../1.4-monitoreo-y-control/trazabilidad-t6.md) cita las rutas del contrato como evidencia de RF-01 a RF-19.

## Documento original

* [Contrato de la API (Markdown)](../carpeta-docs.md) — `docs/ejecucion/contrato_api.md`
