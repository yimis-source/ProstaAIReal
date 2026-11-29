# Resultados de la prueba de usabilidad RU-01 · 29/11/2026

Tarea 1817 del ciclo 7 ampliado (RD-36), fase C del Plan de Pruebas v1.2. Responsables: Sergio Meneses (moderador) y
Juan Riascos (observador).

**Estado: cerrada con método alterno (RD-42).** Las sesiones con 5 estudiantes de la USC ajenos al proyecto no se
hicieron. RU-01 se evaluó con dos técnicas sobre la versión 0.7.0 (`c51cfc6`, el mismo código de `v0.7-ciclo7`):

1. una prueba interna con un integrante del equipo, siguiendo este guion;
2. una evaluación heurística con las 10 heurísticas de Nielsen (`evaluacion_heuristica_2026-11-29.md`).

- Guion y criterios: `guion_usabilidad.md`.
- Cuestionario y cálculo del SUS: `cuestionario_SUS.md`.
- Caso: `prostate_28` de Task05_Prostate con su máscara de referencia. Uso académico y no diagnóstico.

## 1. Prueba interna

| Participante | Fecha | Moderador | Observador | Perfil |
|---|---|---|---|---|
| Fernando José Angulo Núñez | 29/11/2026 | Sergio | Juan | Integrante del equipo (Tester); conoce el proyecto |

Resultados informados por el equipo:

| Tarea | Resultado |
|---|---|
| T1 acceso con una cuenta nueva | Éxito sin ayuda |
| T2 cargar `prostate_28` con su referencia | Éxito sin ayuda |
| T3 procesar y llegar al resultado | Éxito sin ayuda |
| T4 leer el Dice, ocultar la ROI y verla en 3D | Éxito sin ayuda |
| T5 descargar el resultado, buscar el estudio y usar el asistente | Éxito sin ayuda |
| Errores | 0 |
| Tiempo total de T1 a T5 | 45 min |
| Aviso de uso académico y no diagnóstico | Lo identificó en todas las pantallas de resultados |
| SUS | No se aplicó en la prueba interna |

## 2. Evaluación heurística

17 hallazgos: 4 de severidad 2 y 13 de severidad 1; ninguno de severidad 3 o 4 y ninguno impide T1 a T5. Los de
severidad 2 se corrigieron el mismo día (D-058 a D-060; HE-01 en parte). Detalle en
`evaluacion_heuristica_2026-11-29.md`.

## 3. Resumen frente a los criterios

| Criterio del guion | Meta | Resultado | ¿Cumple? |
|---|---|---|---|
| T2, T3 y T4 sin asistencia | Al menos 4 de 5 en cada una | 1 de 1 en la prueba interna | Sí, con método alterno |
| Tasa de éxito sin ayuda de T1 a T5 | 80 % o más | 100 % (5 de 5 tareas, 1 participante) | Sí, con método alterno |
| SUS promedio | 68 o más | No se aplicó | No evaluado |
| Aviso no diagnóstico reconocido | Al menos 4 de 5 | 1 de 1; la heurística lo confirma visible en todas las pantallas de resultados | Sí, con método alterno |
| Hallazgos de severidad Alta sin decisión | Ninguno | Ninguno (la heurística no encontró severidad 3 o 4) | Sí |

**Conclusión sobre RU-01:** se cierra con el método alterno que aprobó el Director (RD-42). Con un solo participante
del equipo, la prueba no reemplaza a la de usuarios ajenos: el participante conoce el proyecto y no hay SUS. Por eso
las sesiones con 5 estudiantes y el SUS quedan como mejora para una versión posterior, no como pendiente de este
proyecto. Si se hacen, las tablas de abajo sirven para anotarlas.

## 4. Tablas para las sesiones con estudiantes (mejora posterior)

| Participante | Fecha | Moderador | Observador | Navegador y resolución | Perfil (sin datos personales) |
|---|---|---|---|---|---|
| P1 a P5 | | | | | |

| Participante | T1 | T2 | T3 | T4 | T5 | Errores | Usó el asistente | Vio el aviso | SUS |
|---|---|---|---|---|---|---:|---|---|---:|
| P1 a P5 | | | | | | | | | |
