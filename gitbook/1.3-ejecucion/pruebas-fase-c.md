# Pruebas de la fase C

Resultados de la fase C del Plan de Pruebas, ejecutada el 29/11/2026 después del cierre del ciclo 7 (RD-40), sobre la versión `v0.7-ciclo7`. Resuelve lo que la fase B dejó a cargo del equipo: Edge, WebKit, PostgreSQL 16 y la usabilidad RU-01. Sus correcciones forman la versión 0.7.1 (etiqueta `v0.7.1`).

## Ficha

| Campo | Detalle |
|---|---|
| Paquete EDT | 1.3.4 (pruebas del producto) |
| Fecha y versión | 29/11/2026, entre media mañana y el inicio de la tarde; `v0.7-ciclo7`, commit `2e7c6b9` (mismo código que `c51cfc6`, API 0.7.0). Las correcciones pasan a la versión 0.7.1 |
| Autores | Fernando José Angulo Núñez (ambiente, regresión, carga y estrés); Juan David Riascos Erazo (seguridad); Sergio Gabriel Meneses Silva (compatibilidad y correcciones de la interfaz); Yeison Bolaños Ruiz (carga, estrés y PostgreSQL 16); Yimis Buenaventura (decisiones y trazabilidad T9) |
| Plan | Plan de Pruebas v1.1 y v1.2 (`docs/docsf/1.2 Planeación/`) |
| Formato | Markdown en el repositorio, con los CSV, JSON y capturas de cada prueba |

## Contenido principal

* **Ambiente:** un solo equipo con CPU (AMD Ryzen 5 5600G, 30,7 GB de RAM, sin GPU) y Arch Linux. Python 3.12.14 y 3.11.18, PostgreSQL 18.7 y 16.16, Playwright con Chromium 159, Firefox 159 y WebKit 27.2, Microsoft Edge 158, Locust 2.47.0, pip-audit y OWASP ZAP 2.17.0. Solo casos públicos de MSD Task05 y archivos sintéticos.
* **Humo y regresión:** pasan. Entorno desde cero con `uv sync --extra dev --locked` y `npm ci`; 405 de 405 pruebas con PostgreSQL 18.7 y el modelo real; recorrido de CU01 a CU06 de 16 de 16 pasos en 26 s, con el aviso de uso no diagnóstico visible. CP-REG-02, que la fase B no ejecutó, pasa con observación: el control de calidad revisa 48 casos y excluye 0; la división 22/5/5 no tiene intersecciones; `verificar_roi.py` da 5 de 5 casos y Dice medio 0,8925. PROMISE12 no está en el equipo, así que esa comparación no se repitió.
* **Seguridad (repetida):** igual que en la fase B. Sin alertas altas en ZAP; los mismos 158 avisos de pip-audit y 4 de npm audit (RT-15); aislamiento entre usuarios, tokens, errores y zip slip bien. CP-SEG-10 sigue sin pasar: los ingresos fallidos no tienen límite (RT-14). La revisión P6 no encuentra datos personales en la base, el almacenamiento, el registro ni el `.zip` exportado.
* **Carga y estrés (repetidos):** con 1 usuario que procesa y 10 que navegan, 0 errores 5xx y p95 del historial de 28 ms (en la fase B, 4,6 s). En la rampa, 72 de 72 trabajos completados y el límite de 120 s se pasa entre 10 y 15 usuarios, igual que en la fase B. Las subidas demasiado grandes se rechazan con 422. Con PostgreSQL caído, el trabajo en curso queda colgado otra vez (D-053, RT-16). Después del estrés la API retiene unos 320 a 385 MB (D-057).
* **Compatibilidad:** el recorrido de CU01 a CU06 pasa en 4 navegadores (Edge, WebKit, Chromium y Firefox) a 1280×720, 1366×768 y 1920×1080: 12 de 12, sin errores de consola, tras corregir D-056. La suite da 405 de 405 con PostgreSQL 16.16 y Python 3.12 y 3.11, y con PostgreSQL 18.7. Windows 11 con WSL2 (CP-COM-03) no se ejecutó, por no tener un equipo con Windows 11 (RD-41).
* **Usabilidad (RU-01):** cerrada con método alterno (RD-42). En la prueba interna, Fernando, integrante del equipo, completó T1 a T5 sin ayuda en 45 min, con 0 errores, e identificó el aviso; el SUS no se aplicó (datos informados por el equipo). La evaluación heurística con las 10 heurísticas de Nielsen dio 17 hallazgos, 4 de severidad 2 y 13 de severidad 1, ninguno bloqueante. Los 4 de severidad 2 se corrigieron (D-058 a D-060) y el recorrido volvió a pasar en los 4 navegadores.
* **Aceptación:** el equipo ensayó los 9 casos con prostate_34: resultado en 45 s y Dice 0,9105 (datos informados por el equipo). Falta la firma del Propietario del Proyecto.

## Conteo final de los 79 casos (fases A, B y C)

| Tipo | Casos | Pasan | Con observaciones, en parte o con método alterno | No pasa | Verificado por el equipo, falta la firma | No ejecutado, justificado |
|---|---:|---:|---:|---:|---:|---:|
| Sistema | 21 | 21 | 0 | 0 | 0 | 0 |
| Integración | 8 | 8 | 0 | 0 | 0 | 0 |
| Aceptación | 9 | 0 | 0 | 0 | 9 | 0 |
| Regresión | 5 | 4 | 1 (CP-REG-02, PROMISE12) | 0 | 0 | 0 |
| Rendimiento | 5 | 5 | 0 | 0 | 0 | 0 |
| Seguridad | 12 | 9 | 2 (CP-SEG-08, 09) | 1 (CP-SEG-10, RT-14) | 0 | 0 |
| Usabilidad | 6 | 0 | 6 (método alterno, RD-42) | 0 | 0 | 0 |
| Carga | 3 | 3 | 0 | 0 | 0 | 0 |
| Estrés | 4 | 2 | 2 (CP-EST-03 D-053; CP-EST-04 D-057) | 0 | 0 | 0 |
| Compatibilidad | 6 | 5 | 0 | 0 | 0 | 1 (CP-COM-03, RD-41) |
| **Total** | **79** | **57** | **11** | **1** | **9** | **1** |

Se ejecutaron 78 de 79 casos y 77 se aprueban (98,7 %). El único que no pasa (CP-SEG-10) está aceptado como riesgo residual (RT-14). No quedan defectos críticos ni altos abiertos, y el Dice medio es 0,8925 frente a la meta de 0,80.

## Defectos de la fase C

| Id | Severidad y tipo | Qué pasó | Estado |
|---|---|---|---|
| D-055 | Baja, 60 (herramienta de prueba) | El generador de `.zip` de prueba no creaba rutas absolutas | Corregido (Juan) |
| D-056 | Baja, 50 (interfaz) | Sin ícono de la aplicación; Edge registraba un 404 en la consola | Corregido (Sergio) |
| D-057 | Baja, 90 (sistema) | La API retiene unos 320 a 385 MB después del estrés | Aceptado como riesgo residual (RT-17 ampliado, RD-41) |
| D-058 | Baja, 50 (interfaz) | El botón «¿Necesitas ayuda?» tapaba contenido | Corregido (Sergio) |
| D-059 | Baja, 50 (interfaz) | Con el estudio completado, el indicador de pasos seguía en «Procesar» | Corregido (Sergio) |
| D-060 | Baja, 10 (texto) | «Mis estudios» vacío decía «Solo archivos NIfTI» | Corregido (Sergio) |
| D-061 | Baja, 60 (herramienta de prueba) | Sin los NIfTI de PROMISE12, `verificar_fuga.py` informaba «0 casos compartidos» como si hubiera comparado; ahora escribe «No se comparó» | Corregido (Fernando) |

## Decisiones

* **RD-40:** la fase C se adelanta al 29/11, después del cierre del ciclo 7, sobre `v0.7-ciclo7`; sus correcciones y la versión 0.7.1 se etiquetan `v0.7.1`.
* **RD-41:** CP-COM-03 (Windows 11 con WSL2) no se ejecuta, por no tener un equipo con Windows 11 (no ejecución justificada); D-057 se acepta como riesgo residual en RT-17.
* **RD-42:** RU-01 se cierra con el método alterno (prueba interna y evaluación heurística). Las sesiones con 5 estudiantes ajenos y el SUS quedan como mejora posterior.

## Qué queda

Solo la firma y la decisión del Propietario del Proyecto en el acta de aceptación (`reports/pruebas/aceptacion_2026-11-29.md`, tarea 1820). Es el único riesgo abierto (riesgo 12) en los [riesgos residuales](../1.5-cierre/riesgos-residuales.md) v1.4. Cada caso está enlazado a su requisito en la [matriz T9](../1.4-monitoreo-y-control/trazabilidad-t6.md); la fase anterior está en [Pruebas de la fase B](pruebas-fase-b.md).

## Documento original

* [Informe de la fase C (Markdown)](../carpeta-docs.md) — `reports/pruebas/informe_fase_c_2026-11-29.md`
* [Humo, regresión y versiones](../carpeta-docs.md) — `reports/pruebas/humo_2026-11-29_fase_c.md`, `reports/pruebas/regresion_2026-11-29_fase_c.md` y `reports/pruebas/versiones_2026-11-29_fase_c.txt`
* [Verificación de la ROI](../carpeta-docs.md) — `reports/roi/verificacion_roi_2026-11-29.md`
* [Seguridad](../carpeta-docs.md) — `reports/seguridad/seguridad_2026-11-29_fase_c.md`
* [Carga y estrés](../carpeta-docs.md) — `reports/rendimiento/carga_estres_2026-11-29_fase_c.md`
* [Compatibilidad y PostgreSQL 16](../carpeta-docs.md) — `reports/compatibilidad/compatibilidad_2026-11-29_fase_c.md` y `reports/compatibilidad/postgresql16_2026-11-29.md`
* [Usabilidad y evaluación heurística](../carpeta-docs.md) — `reports/usabilidad/usabilidad_2026-11-29.md` y `reports/usabilidad/evaluacion_heuristica_2026-11-29.md`
* [Plan de Pruebas v1.1 y v1.2 (Word)](../carpeta-docs.md) — `docs/docsf/1.2 Planeación/1.2.5 Plan de Pruebas - Prosta-AI v1.1.docx` y `… v1.2.docx`
