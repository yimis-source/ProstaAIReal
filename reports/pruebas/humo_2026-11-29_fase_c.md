# Ambiente, versiones, humo y regresión de la fase C (CP-REG-01 a CP-REG-05) · 29/11/2026

Fase C del Plan de Pruebas v1.2, adelantada al 29/11 después del cierre del ciclo 7 (RD-40). Responsable: Fernando
Angulo (Tester). Uso académico y no diagnóstico: solo casos públicos de MSD Task05, sin datos de personas.

| Dato | Valor |
|---|---|
| Fecha | 29/11/2026, en la mañana y hacia la una de la tarde |
| Versión probada | Etiqueta `v0.7-ciclo7` (commit `2e7c6b9`, fusión del PR #117 en `main`), API `0.7.0`. Su código es idéntico al de `c51cfc6`, la versión final que cita el Plan v1.1: entre las dos solo cambian documentos |
| Equipo y SO | AMD Ryzen 5 5600G (12 hilos), 30,7 GB de RAM, sin GPU; Arch Linux, núcleo 7.3.6 |
| Casos | CP-REG-01, CP-REG-02 (antes no ejecutado), CP-REG-03, CP-REG-04, CP-REG-05 |
| Versiones exactas | `reports/pruebas/versiones_2026-11-29_fase_c.txt` |

## Ambiente desde cero

- Backend: worktree nuevo de la etiqueta y entorno nuevo con `uv sync --extra dev --locked` (Python 3.12.14, torch
  2.5.1+cpu, monai 1.4.0, fastapi 0.115.6, sqlalchemy 2.0.36, alembic 1.14.0). No se reutilizó ningún entorno.
- PostgreSQL 18.7 en un clúster nuevo (`scripts/postgres_local.sh` con `PROSTA_PG_PUERTO=5434`) y una base aparte
  para las pruebas (`prosta_ai_pruebas`).
- Frontend: `npm ci` y `npm run build` en una copia limpia de `frontend/`.
- Aplicación en modo demostración: `scripts/arrancar_demo.sh` (SQLite temporal, migraciones `0001` y `0002`,
  asistente por reglas, clave aleatoria de 54 caracteres) con el modelo real `prostate_mri_anatomy` 0.3.6, en
  `http://localhost:7860`.

## Resultado por caso

| Caso | Criterio del plan | Resultado |
|---|---|---|
| CP-REG-05 | `npm ci && npm run build` sin errores | **Pasa.** Compila en 1,4 s; solo el aviso conocido de tamaño del fragmento de three.js |
| CP-REG-01 | Suite completa con PostgreSQL y el modelo real, 0 fallidas | **Pasa.** 405 de 405 en 27,5 s con PostgreSQL 18.7 |
| CP-REG-04 | Recorrido CU01 a CU06 con el modelo real en < 5 min, aviso visible | **Pasa.** 16 de 16 pasos en 26 s (Chromium 159 a 1366×768, `EST-0001`, lienzo 3D de 782×420), sin errores de consola |
| CP-REG-03 | Dice medio 0,8925 ± 0,005 en los 5 casos de prueba | **Pasa.** 0,8925, con `verificar_roi.py` (ver CP-REG-02) |
| CP-REG-02 | Los informes regenerados de los scripts de los ciclos 1 a 5 coinciden con los de `reports/` | **Pasa con observación** (PROMISE12, abajo). Detalle en `regresion_2026-11-29_fase_c.md` |

La suite se repitió con PostgreSQL 16.16 y con Python 3.11 para CP-COM-04 (Yeison,
`reports/compatibilidad/postgresql16_2026-11-29.md`): 405 de 405 en las dos.

## Después de las correcciones de la fase C

Las correcciones de la fase C (D-055 en el generador de pruebas, D-056 y D-058 a D-060 en la interfaz) y la versión
0.7.1 se integran en `desarrollo` con sus PR. La verificación final sobre `desarrollo` (suite completa, compilación y
humo) queda en el PR de cierre de la fase C.
