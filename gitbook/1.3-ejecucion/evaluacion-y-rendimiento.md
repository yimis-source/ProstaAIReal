# Evaluación del modelo, rendimiento (RR-01) y reproducibilidad (RA-01)

Evidencias de calidad del producto: las métricas del modelo en el conjunto de prueba (ciclo 5), el tiempo de procesamiento de un estudio por la API web (ciclo 6), la reproducibilidad desde un clon limpio (RA-01, ciclo 7) y su repetición en la fase B de pruebas sobre la versión final 0.7.0.

## Ficha

| Campo | Detalle |
|---|---|
| Paquete EDT | 1.3.4 (pruebas: evaluación técnica del modelo y pruebas del producto) |
| Fecha y versión | Informe de métricas del ciclo 5 (evaluación del 19/11/2026, tarea 1605); RR-01 por la API del 27/11/2026 (tarea 1715); RA-01 del 27/11/2026 (tarea 1807); fase B del 29/11/2026 (tareas 1810 y 1814 a 1818) |
| Autores | Equipo Prosta-AI; RR-01 por la API y RA-01: Fernando José Angulo Núñez (Tester) |
| Formato | Markdown en el repositorio |

## Contenido principal

* **Condiciones de la evaluación:** modelo preentrenado `prostate_mri_anatomy` 0.3.6 y los 5 casos de prueba de MSD Task05 de la división por paciente (semilla 2026), con la misma ruta de ejecución de la aplicación.
* **Métricas:** Dice 0,8925 ± 0,0340 e IoU 0,8071 ± 0,0534 en los 5 casos; la meta de RF-24 es un Dice medio de 0,80 o más.
* **Ajuste fino:** el modelo ajustado con Task05 (tarea 1603) dio Dice 0,8735 ± 0,0317 en los mismos casos y no se adoptó.
* **RR-01 por la API:** los 5 casos de prueba enviados a la API web con PostgreSQL y la tarea en segundo plano, en CPU (AMD Ryzen 5 5600G, sin GPU). Los 5 se completaron.
* **Tiempos:** procesamiento, de «Procesar» al resultado, con media de 15,2 s y máximo de 17,5 s; de punta a punta, con la carga, media de 20,8 s y máximo de 24,0 s. RR-01 pide 120 s o menos: **se cumple**.
* **Métricas por la API:** Dice medio 0,892 e IoU medio 0,807, los mismos valores de la evaluación del modelo.
* **Límites:** cinco casos y un solo equipo; los tiempos de CPU no se comparan con los de GPU (Colab), que medían solo la inferencia, sin la API ni la base.
* **Versión medida:** la API de `desarrollo` antes de integrar la ruta del resultado; el script tomó Dice e IoU del detalle del estudio (defecto D-032).
* **RA-01:** desde un clon limpio, 241 pruebas en verde y `prostate_34` con Dice 0,910 por la API; se cumplía con dos observaciones (transitivas sin fijar, proxy de Vite fijo en el puerto 8000). Las dos se corrigieron en el ciclo 7 ampliado (`backend/uv.lock` versionado, `[build-system]` y `VITE_API_URL`) y en la fase B el entorno se armó desde cero con `uv sync --extra dev --locked` y `npm ci`: **RA-01 se cumple**.
* **Fase B sobre la versión 0.7.0:** la evaluación da el mismo Dice (0,8925 ± 0,0340); 405 pruebas pasan con PostgreSQL y el modelo real; con 5 usuarios procesando a la vez el trabajo más lento tarda 68,4 s, y el límite de 120 s se pasa entre 10 y 15 usuarios que procesan sin pausa. Detalle en [Pruebas de la fase B](pruebas-fase-b.md).

## Documento original

* [Informe de métricas y límites del ciclo 5 (Markdown)](../carpeta-docs.md) — `reports/evaluacion/informe_metricas_ciclo5.md`
* [RR-01 por la API con los casos de prueba (Markdown)](../carpeta-docs.md) — `reports/rendimiento/rr01_api_2026-11-27.md`
* [RA-01, reproducibilidad desde un clon limpio (Markdown)](../carpeta-docs.md) — `reports/reproducibilidad/ra01_2026-11-27.md`
* [Regresión de la fase B, con la evaluación del modelo (Markdown)](../carpeta-docs.md) — `reports/pruebas/regresion_2026-11-29.md`
* [Carga y estrés de la fase B (Markdown)](../carpeta-docs.md) — `reports/rendimiento/carga_2026-11-29.md` y `reports/rendimiento/estres_2026-11-29.md`
* [Modelo y licencias (Markdown)](../carpeta-docs.md) — `docs-tecnicos/modelo-y-licencias.md`
