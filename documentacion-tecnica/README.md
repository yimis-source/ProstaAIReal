# Prosta-AI: documentación técnica

Prosta-AI es un proyecto académico (Gestión de Proyectos de TI, Ingeniería de Sistemas, Universidad Santiago de
Cali, 2026-2) que segmenta en 3D la próstata en resonancia magnética (NIfTI), devuelve la región de interés (ROI)
a la rejilla de la imagen original y mide Dice e IoU contra una máscara de referencia. Se usa de dos formas: por
línea de comandos (scripts del pipeline y de evaluación) y con una aplicación web (API FastAPI, PostgreSQL e
interfaz React) para cargar un estudio NIfTI o una serie DICOM en `.zip`, procesarlo en segundo plano, ver la
ROI corte a corte o en 3D, descargar el resultado, consultar y eliminar estudios del historial y preguntar al
asistente de orientación (CU06). La misma aplicación se puede publicar como demostración en un solo contenedor
(`Dockerfile`).

> **Uso académico y experimental.** Los resultados no son un diagnóstico, no sustituyen la valoración de un
> profesional de la salud y el programa no es un dispositivo médico.

## Organización

| Página | Contenido |
|---|---|
| [Introducción](introduccion.md) | Propósito y alcance de la versión entregada |
| [Instalación](instalacion.md) | Requisitos, entorno, datos, modelo, PostgreSQL, frontend, demostración y pruebas |
| [Arquitectura](arquitectura.md) | Carpetas, componentes y diagramas |
| [Código](codigo.md) | Módulos del pipeline, de la API, del procesamiento, del frontend, scripts y entrenamiento |
| [Flujo](flujo.md) | De la carga del estudio a la ROI en pantalla, y la ruta por línea de comandos |
| [Uso](uso.md) | Comandos reales y salidas esperadas |
| [Decisiones](decisiones.md) | Tecnologías elegidas y por qué |
| [Limitaciones](limitaciones.md) | Límites conocidos y lo que quedó fuera |

## Estado de la versión del ciclo 7 (29/11/2026)

El desarrollo sigue TSP en 7 ciclos. Los ciclos 1 a 6 están cerrados (etiquetas `v0.1-ciclo1` a `v0.6-ciclo6`):
datos, control de calidad y división por paciente; segmentación 3D con un modelo preentrenado; ROI e imagen con
aviso; evaluación técnica (Dice medio 0,8925 ± 0,0340 en los 5 casos de prueba). El ciclo 6 dejó la aplicación
web con CU01 a CU05 y RR-01 medido por la API (máximo 17,5 s de procesamiento y 24,0 s de punta a punta en los 5
casos de prueba). El ciclo 7 es el cierre: la noche del 28/11 (RD-36) se reincorporaron la carga de DICOM en
`.zip`, el asistente CU06, el visor 3D, la demostración y lo que la versión base del equipo ya tenía (eliminar
estudios, exportar el resultado, la pantalla de inicio con accesos y la página del asistente). El 29/11 (RD-43)
la 0.7.1 sumó la interfaz igual a las pantallas originales (barra lateral, comparador con dos visores,
animaciones), el visor 3D con la ROI dentro del volumen y un corte axial, y D-062; después, el logo. Paquete
`prosta-ai` versión 0.7.1, esquema de base en la revisión `0002` de Alembic (el ciclo 7 no cambió el esquema) y
`backend/uv.lock` versionado. RU-01 no se realizó con personas.
