# Prosta-AI: documentación técnica

Prosta-AI es un proyecto académico (Gestión de Proyectos de TI, Ingeniería de Sistemas, Universidad Santiago de
Cali, 2026-2) que segmenta en 3D la próstata en resonancia magnética (NIfTI), devuelve la región de interés (ROI)
a la rejilla de la imagen original y mide Dice e IoU contra una máscara de referencia. Se usa de dos formas: por
línea de comandos (scripts del pipeline y de evaluación) y con una aplicación web (API FastAPI, PostgreSQL e
interfaz React) para cargar un estudio, procesarlo en segundo plano, ver la ROI corte a corte y consultar el
historial.

> **Uso académico y experimental.** Los resultados no son un diagnóstico, no sustituyen la valoración de un
> profesional de la salud y el programa no es un dispositivo médico.

## Organización

| Página | Contenido |
|---|---|
| [Introducción](introduccion.md) | Propósito y alcance de la versión entregada |
| [Instalación](instalacion.md) | Requisitos, entorno, datos, modelo, PostgreSQL, frontend y pruebas |
| [Arquitectura](arquitectura.md) | Carpetas, componentes y diagramas |
| [Código](codigo.md) | Módulos del pipeline, de la API, del procesamiento, del frontend, scripts y entrenamiento |
| [Flujo](flujo.md) | De la carga del estudio a la ROI en pantalla, y la ruta por línea de comandos |
| [Uso](uso.md) | Comandos reales y salidas esperadas |
| [Decisiones](decisiones.md) | Tecnologías elegidas y por qué |
| [Limitaciones](limitaciones.md) | Límites conocidos y lo que quedó fuera |

## Estado de la versión congelada (27/11/2026)

El desarrollo sigue TSP en 7 ciclos. Los ciclos 1 a 5 están cerrados (etiquetas `v0.1-ciclo1` a `v0.5-ciclo5`):
datos, control de calidad y división por paciente; segmentación 3D con un modelo preentrenado; ROI e imagen con
aviso; evaluación técnica (Dice medio 0,8925 ± 0,0340 en los 5 casos de prueba). El ciclo 6 dejó la aplicación
web con CU01 a CU05 (paquete `prosta-ai` versión 0.6.0, esquema de base en la revisión `0002` de Alembic) y RR-01
medido por la API (máximo 17,5 s de procesamiento y 24,0 s de punta a punta en los 5 casos de prueba). Fuera de
la versión entregada: CU06 (asistente), visor 3D y DICOM; RU-01 no se realizó con personas. El ciclo 7 es el
cierre del proyecto.
