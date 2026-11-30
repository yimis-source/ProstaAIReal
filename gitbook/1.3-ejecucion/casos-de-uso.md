# Diagrama de casos de uso

Modelo UML de las interacciones del usuario académico con Prosta-AI; sustenta los requisitos funcionales y el diseño de las pantallas.

## Ficha

| Campo | Detalle |
|---|---|
| Paquete EDT | 1.3.1.1 |
| Fecha y versión | No indicadas; archivo marcado «corregido» |
| Responsable | Analista y diseñador, según la EDT del Plan de alcance |
| Formato | Imagen PNG |

## Contenido principal

![Diagrama de casos de uso de Prosta-AI](../imagenes/casos-de-uso.png)

* **Actor único:** el usuario académico (estudiante o docente).
* **CU00** Inicio: accesos rápidos, últimos estudios y entrada al asistente (pantalla de inicio del diseño).
* **CU01** Acceder a la aplicación.
* **CU02** Cargar estudios de MRI de prueba.
* **CU03** Ejecutar el procesamiento automático.
* **CU04** Visualizar y comparar la ROI.
* **CU05** Consultar estudios y resultados registrados.
* **CU06** Consultar orientación mediante agentes de IA (opcional).
* **En la versión entregada (0.7.0):** CU00 a CU06 completos. CU06 había quedado fuera con el recorte del 24/11 y entró con la ampliación del ciclo 7 (RD-36): un asistente de orientación por reglas, con filtro clínico, en un panel y en su propia pantalla. CU02 acepta NIfTI y DICOM en `.zip`; CU04 suma la vista 3D de la ROI y la descarga del resultado; CU05, eliminar un estudio. En la 0.7.1 (RD-43), CU04 compara la imagen con y sin la ROI en dos visores sincronizados y la vista 3D ubica la ROI dentro del volumen con un corte axial. Ver [Replanificación de los ciclos 6 y 7](../1.4-monitoreo-y-control/replanificacion-ciclos-6-y-7.md) y [Lanzamientos y postmortems](../1.4-monitoreo-y-control/ciclos-tsp.md).
* **«Procesar»:** CU03 se inicia con el botón «Procesar», como pide la SRS; el defecto D-006 («Ejecutar» en lugar de «Procesar») quedó cerrado el 27/11.
* **Prueba de punta a punta:** el recorrido de CU01 a CU06 en el navegador pasa 16 de 16 pasos en la fase B (ver [Pruebas de la fase B](pruebas-fase-b.md)).
* Los casos de uso se enlazan con los requisitos en el [SRS](requisitos.md) y con las pantallas del [diseño de interfaz](diseno-de-interfaz.md).

## Documento original

* [Diagrama de casos de uso (PNG)](../carpeta-docs.md) — `docs/docsf/1.3 Ejecución/1.3.1.1 Requerimientos - Caso de uso (corregido).png`
* [Resumen en Markdown del repositorio](../carpeta-docs.md) — `docs/ejecucion/01_requisitos.md`
