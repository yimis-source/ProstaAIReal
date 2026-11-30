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
* **En la versión entregada (0.7.0):** están todas las pantallas del diseño. El inicio tiene accesos rápidos, los últimos estudios y la entrada al asistente; la pantalla del asistente y el módulo de orientación, que habían quedado fuera el 24/11, entraron con la ampliación del ciclo 7 (RD-36), junto con un panel del asistente en todas las pantallas con sesión. El visor de la ROI alterna entre la vista por cortes y una vista 3D de la superficie de la ROI, y tiene el botón «Descargar resultado»; «Mis estudios» permite eliminar un estudio. CU03 se inicia con «Procesar»; el defecto D-006 quedó cerrado el 27/11.
* **En la versión 0.7.1 (29/11, RD-43):** la interfaz se rehízo igual a estas pantallas: barra lateral «Espacio de trabajo» con el logo de Prosta-AI, indicador de pasos con línea de avance, procesamiento con barra de avance, comparador de la ROI con dos visores sincronizados («Original» y «Original + ROI», mismo corte y zoom), vista 3D que ubica la ROI dentro del volumen con un corte axial, «Mis estudios» con cifras y filtros, fuente Inter y animaciones breves que se apagan con «reducir movimiento».
* **Compatibilidad:** el recorrido pasa en Chromium y Firefox a 1280×720, 1366×768 y 1920×1080; a 1280×720 el botón del asistente tapaba «Cargar estudio» y se corrigió (D-01 a D-03; ver [Pruebas de la fase B](pruebas-fase-b.md)).
* **Módulos:** siete componentes (presentación React, API, validación y preparación, segmentación y ROI, evaluación, repositorios y archivos, orientación opcional); la orientación es el paquete `assistant` del backend; ver [arquitectura de software](arquitectura-de-software.md).
* **Aviso:** el aviso de resultado experimental se mantiene visible, también en pantallas pequeñas.
* **Pantallas pequeñas:** menú desplegable, tarjetas apiladas y tablas con desplazamiento horizontal.
* **Relación:** corresponde a las actividades 1307 y 1308 del Ciclo 2.

## Documento original

* [Diseño de interfaz y módulos (PDF)](../carpeta-docs.md) — `docs/docsf/1.3 Ejecución/1.3.2.1 Diseño de interfaz y módulos del sistema.pdf`
* [Resumen en Markdown del repositorio](../carpeta-docs.md) — `docs/ejecucion/03_modulos.md`
