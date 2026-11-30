# Prosta-AI

**Prosta-AI** es un proyecto académico de la Universidad Santiago de Cali (Facultad de Ingeniería, Programa de Ingeniería de Sistemas), desarrollado en la asignatura Gestión de Proyectos de TI, periodo 2026-2. Consiste en una aplicación web que carga estudios de resonancia magnética (MRI) de próstata públicos y anonimizados, los segmenta en 3D con un modelo de IA y muestra la región de interés (ROI) superpuesta a la imagen original.

> **Aviso de uso académico.** Prosta-AI es experimental y educativa. **No es diagnóstica**, no tiene uso clínico, no es un dispositivo médico y sus resultados no deben usarse para tomar decisiones sobre la salud de nadie.

El proyecto se gestiona con la Guía del PMBOK (sexta edición) y plantillas PM²/Open PM; el producto se desarrolla con TSP (Team Software Process) en siete ciclos. Los requisitos siguen la norma ISO/IEC/IEEE 29148. El docente y propietario del proyecto es el Ing. Jair Enrique Sanclemente Castro.

## Equipo y roles

| Integrante | Rol de desarrollo | Rol de gestión |
|---|---|---|
| Yimis Buenaventura | Director de proyecto / Líder | Trazabilidad |
| Juan David Riascos Erazo | Analista | Monitoreo y control |
| Sergio Gabriel Meneses Silva | Diseñador | Cierre |
| Yeison Bolaños Ruiz | Desarrollador | Inicio |
| Fernando José Angulo Núñez | Tester | Planeación |

## Cómo está organizado el libro

Este sitio tiene dos partes: **Gestión del proyecto** (esta) y **Documentación de desarrollo** (documentación técnica del programa), que se eligen en el menú superior.

La parte de gestión sigue la Estructura de Desglose del Trabajo (EDT) por grupos de procesos. Cada página resume un documento entregado o un documento del repositorio y enlaza al original en GitHub.

| Grupo | Contenido | Primera página |
|---|---|---|
| 1.1 Inicio | Acta de constitución y matriz de partes interesadas | [Acta de constitución](1.1-inicio/acta-de-constitucion.md) |
| 1.2 Planeación | Planes de dirección, alcance, tiempo y calidad; trazabilidad, EDT, actividades, hitos y cronograma | [Plan para la dirección](1.2-planeacion/plan-para-la-direccion.md) |
| 1.3 Ejecución | Requisitos, casos de uso, diseño, arquitecturas, contrato de la API, evaluación del modelo y rendimiento, pruebas de la fase B y demostración | [Requisitos](1.3-ejecucion/requisitos.md) |
| 1.4 Monitoreo y control | Artefactos de control TSP, lanzamientos y postmortems, replanificación de los ciclos 6 y 7 y trazabilidad T6 a T10 | [Artefactos TSP](1.4-monitoreo-y-control/artefactos-tsp.md) |
| 1.5 Cierre | Riesgos residuales y registro de decisiones | [Riesgos residuales](1.5-cierre/riesgos-residuales.md) |

## Estado final

Los siete ciclos están cerrados; el ciclo 7 se cerró con la 0.7.0 (`v0.7-ciclo7`) y, tras la fase C de pruebas, la versión final es la 0.7.1 (`v0.7.1`), que trae las correcciones de la fase C y, por RD-43, el rediseño de la interfaz igual a las pantallas originales, el visor 3D con la ROI dentro del volumen y D-062. La aplicación entrega CU00 a CU06: inicio, acceso, carga de NIfTI y de DICOM en `.zip` (convertido a NIfTI sin metadatos), procesamiento, comparador de la ROI por cortes con dos visores sincronizados, vista 3D que ubica la ROI dentro del volumen con un corte axial, descarga del resultado, «Mis estudios» con la opción de eliminar y un asistente de orientación por reglas que rechaza las preguntas de salud. DICOM, CU06 y el visor 3D habían quedado fuera con el recorte del 24/11 y entraron con la ampliación del ciclo 7 de la noche del 28/11 (RD-36).

En los 5 casos de prueba el modelo da un Dice de 0,8925 ± 0,0340. En la fase B de pruebas sobre la versión final pasan las 405 pruebas automáticas y el recorrido de CU01 a CU06 en el navegador; con 5 usuarios procesando a la vez ningún trabajo pasa de 68,4 s frente a los 120 s de RR-01; la seguridad no tiene hallazgos críticos ni altos; Chromium y Firefox pasan en tres resoluciones. RA-01 se cumple. La fase C del 29/11, después del cierre, sumó Edge, WebKit y PostgreSQL 16 y cerró RU-01 con método alterno (RD-42); Windows 11 con WSL2 no se ejecutó (RD-41). Quedan a cargo del equipo la firma del docente en la aceptación y crear el Space de la demostración. Después de la fase C entraron el rediseño, el visor 3D en el volumen y D-062 (RD-43): compilación limpia, 407 pruebas del backend y recorrido de 16 pasos con el modelo real: 16 de 16 pasos en Chromium 159, Firefox 159 y WebKit 27.2, sin errores de consola (WebKit ya sin el de D-062); Edge no se repitió porque el ejecutable usado en la fase C ya no estaba en el equipo. Pruebas: 407 de 407 (366 del backend con PostgreSQL 18 y el modelo real, y 41 de `tests/`). Detalle en [Trazabilidad T10](1.4-monitoreo-y-control/trazabilidad-t6.md), [Pruebas de la fase B](1.3-ejecucion/pruebas-fase-b.md), [Pruebas de la fase C](1.3-ejecucion/pruebas-fase-c.md), [Demostración](1.3-ejecucion/demostracion.md) y [Evaluación del modelo y rendimiento](1.3-ejecucion/evaluacion-y-rendimiento.md).

## Calendario de hitos

Fechas de la Lista de hitos (11/10/2026), coherentes con el Acta de constitución; la última columna da la fecha de cierre de cada hito con las replanificaciones (H009 con la ampliación del ciclo 7; la aceptación del docente, pendiente). Más detalle en [Lista de hitos](1.2-planeacion/lista-de-hitos.md) y [Cronograma](1.2-planeacion/cronograma.md).

| Hito | Fecha | Qué se entrega | Cierre |
|---|---|---|---|
| H001 | 05/10/2026 | Acta aprobada, registro de interesados y requisitos iniciales archivados en la carpeta de gestión. | 05/10/2026 |
| H002 | 12/10/2026 | Plan para la Dirección del Proyecto aprobado y especificación de requisitos con matriz de trazabilidad (Entregable 1). | 12/10/2026 |
| H003 | 25/10/2026 | Ciclo 1 cerrado: fichas de cada dataset (procedencia, licencia, criterios de inclusión y exclusión) e informe de datos. | 25/10/2026 |
| H004 | 30/10/2026 | Ciclo 2 cerrado: datos preprocesados y divididos por paciente, con informe del Tester sobre la ausencia de mezcla (Entregable 2), y diseño de la solución (Entregable 3). | 30/10/2026 |
| H005 | 13/11/2026 | Ciclo 3 cerrado: modelo de segmentación 3D operativo que procesa un estudio de prueba, con configuración y pesos documentados (Entregable 4). | 10/11/2026 (replanificado) |
| H006 | 20/11/2026 | Ciclo 4 cerrado: ROI superpuesta a la imagen original, con explicación, límites y aviso de uso experimental (Entregable 5). | 12/11/2026 (replanificado) |
| H007 | 25/11/2026 | Ciclo 5 cerrado: informe con Dice e IoU, análisis de errores y limitaciones, y confirmación de la división por paciente. | 23/11/2026 |
| H008 | 02/12/2026 | Ciclo 6 cerrado: aplicación web con el flujo completo operativo y evidencias de calidad (Entregables 6 y 7). | 27/11/2026 (replanificado el 24/11) |
| H009 | 09/12/2026 | Ciclo 7 cerrado: cierre académico, documentación final completa y repositorio organizado; el docente acepta la finalización (Entregable 8). | 29/11/2026, con la ampliación del ciclo 7 (replanificado el 24/11, el 27/11 y el 28/11); la aceptación del docente está pendiente |

## Repositorio

Documentos originales: ver [Carpeta de documentos](carpeta-docs.md).
