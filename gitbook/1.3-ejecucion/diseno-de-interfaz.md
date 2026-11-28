# Diseño de interfaz y módulos del sistema

Presenta la navegación entre las pantallas de los casos de uso CU01 a CU06 y los módulos del sistema con sus responsabilidades.

## Ficha

| Campo | Detalle |
|---|---|
| Paquete EDT | 1.3.2.1 |
| Fecha y versión | 23/10/2026 |
| Autores | Yeison Bolaños Ruiz, Juan David Riascos Erazo, Sergio Gabriel Meneses Silva, Yimis Buenaventura y Fernando José Angulo Núñez |
| Responsable | Sergio Gabriel Meneses Silva (Diseñador) |
| Formato | PDF |

## Contenido principal

* **Dos figuras:** diagrama de navegación entre pantallas y diagrama de módulos con sus relaciones.
* **Pantallas:** inicio, acceso (usuario, contraseña y primera vez), cargar estudios, procesamiento, visualizar ROI, mis estudios y asistente IA.
* **Navegación:** menú lateral en todo el espacio de trabajo; el botón «Procesar» inicia el procesamiento en la misma pantalla y «Ver resultados» lleva al visor de la ROI.
* **En la versión entregada:** CU06, la pantalla «asistente IA» y el módulo de orientación opcional quedaron fuera (replanificación del 24/11; ver [Replanificación de los ciclos 6 y 7](../1.4-monitoreo-y-control/replanificacion-ciclos-6-y-7.md)). En la interfaz, CU03 se inicia con el botón «Procesar»; el defecto D-006 («Ejecutar» en lugar de «Procesar») quedó cerrado el 27/11.
* **Módulos:** siete componentes (presentación React, API, validación y preparación, segmentación y ROI, evaluación, repositorios y archivos, orientación opcional); ver [arquitectura de software](arquitectura-de-software.md).
* **Aviso:** el aviso de resultado experimental se mantiene visible, también en pantallas pequeñas.
* **Pantallas pequeñas:** menú desplegable, tarjetas apiladas y tablas con desplazamiento horizontal.
* **Relación:** corresponde a las actividades 1307 y 1308 del Ciclo 2.

## Documento original

* [Diseño de interfaz y módulos (PDF)](../carpeta-docs.md) — `docs/docsf/1.3 Ejecución/1.3.2.1 Diseño de interfaz y módulos del sistema.pdf`
* [Resumen en Markdown del repositorio](../carpeta-docs.md) — `docs/ejecucion/03_modulos.md`
