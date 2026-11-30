# Pruebas de la fase B

Resultados de la fase B del Plan de Pruebas v1.0, ejecutada el 29/11/2026 sobre la versión final 0.7.0, con la ampliación del ciclo 7 (DICOM, asistente CU06, visor 3D, eliminar, exportar y demostración).

## Ficha

| Campo | Detalle |
|---|---|
| Paquete EDT | 1.3.4 (pruebas del producto) |
| Fecha y versión | 29/11/2026; versión 0.7.0, integración local de las ramas de los integrantes (`e93c02b` al congelar, `fc70c4d` con las correcciones y `c51cfc6` como versión final); tareas 1810 a 1818 |
| Autores | Fernando José Angulo Núñez (humo, regresión, rendimiento, carga y estrés); Juan David Riascos Erazo (seguridad); Sergio Gabriel Meneses Silva (compatibilidad y usabilidad) |
| Formato | Markdown en el repositorio, con los CSV, JSON y capturas de cada prueba |

## Contenido principal

* **Ambiente:** un solo equipo con CPU (AMD Ryzen 5 5600G, 30,7 GB de RAM, sin GPU) y Arch Linux; entorno del backend desde cero con `uv sync --extra dev --locked`, PostgreSQL 18.7 local y el modelo real `prostate_mri_anatomy` 0.3.6. Solo casos públicos de MSD Task05 y archivos sintéticos.
* **Humo y regresión:** pasan. 405 pruebas con PostgreSQL y el modelo real, sin fallos; recorrido de CU01 a CU06 en el navegador, 16 de 16 pasos en 26 s, con el aviso de uso no diagnóstico visible; la evaluación del modelo da el mismo Dice (0,8925 ± 0,0340); la interfaz se instala y compila desde cero.
* **Rendimiento complementario:** pasa. p95 de las consultas ≤ 26,3 ms con un trabajo en curso (criterio 1 s) y pico de memoria de 1,51 GB (criterio 4 GB).
* **Carga (Locust):** la primera corrida encontró D-REN-01 (la carga de un estudio bloqueaba la API unos 5 s). Corregido, pasa: p95 de la consulta de estado 23 ms; el trabajo más lento tarda 40,2 s con 3 usuarios y 68,4 s con 5; 0 errores 5xx.
* **Estrés:** pasa. El límite de 120 s de RR-01 se pasa entre 10 y 15 usuarios que procesan sin pausa, sin errores 5xx ni trabajos perdidos (73 de 73 completados); las subidas demasiado grandes se rechazan con 422. Con PostgreSQL caído la API se recupera sola, pero el trabajo en curso queda colgado (D-EST-01).
* **Compatibilidad:** Chromium y Firefox pasan a 1280×720, 1366×768 y 1920×1080 (el botón del asistente tapaba «Cargar estudio» a 1280×720 y se corrigió, D-01 a D-03); WebKit no se pudo lanzar en Linux; Python 3.11 y 3.12 dan el mismo resultado. Edge y Windows 11 con WSL2 quedan pendientes.
* **Seguridad:** sin hallazgos críticos ni altos. OWASP ZAP base (pasivo, sin sesión), pip-audit y npm audit ejecutados; los nombres de archivo no llegan al disco ni a la base, el zip slip se rechaza y cada usuario solo ve, exporta, consulta con el asistente y borra lo suyo. Quedan como riesgos residuales los intentos de acceso sin límite (RT-14 propuesto), las cabeceras de seguridad, `/docs` público en la demostración y la actualización de starlette y python-multipart.
* **Usabilidad (RU-01):** preparada con guion de 5 tareas, cuestionario SUS y plantilla de resultados. Las sesiones con personas reales están pendientes, a cargo del equipo.
* **Aceptación:** la revisión de la versión final con el Propietario del Proyecto (tarea 1820) está pendiente.
* **Defectos:** H1 (versión 0.6.0), H2 (menú con sesión), D-01 a D-03 y D-REN-01 quedaron cerrados en la versión final; D-EST-01, D-EST-02 y D-SEG-01 a D-SEG-06 quedan como riesgos residuales o aceptados.
* **Trazabilidad:** cada caso está enlazado a su requisito en la [matriz de trazabilidad](../1.4-monitoreo-y-control/trazabilidad-t6.md) (desde T8; hoy T10); el modelo y RR-01 se resumen en [Evaluación del modelo y rendimiento](evaluacion-y-rendimiento.md).
* **Después de la fase B:** la fase C del mismo 29/11 resolvió Edge, WebKit, PostgreSQL 16 y RU-01, y dejó pendiente solo la firma de la aceptación. Ver [Pruebas de la fase C](pruebas-fase-c.md).

## Documento original

* [Ambiente, versiones y humo (Markdown)](../carpeta-docs.md) — `reports/pruebas/humo_2026-11-29.md` y `reports/pruebas/versiones_2026-11-29.txt`
* [Regresión (Markdown)](../carpeta-docs.md) — `reports/pruebas/regresion_2026-11-29.md`
* [Rendimiento complementario (Markdown)](../carpeta-docs.md) — `reports/rendimiento/rendimiento_complementario_2026-11-29.md`
* [Carga con Locust (Markdown y CSV)](../carpeta-docs.md) — `reports/rendimiento/carga_2026-11-29.md` y `reports/rendimiento/carga_2026-11-29/`
* [Estrés (Markdown y CSV)](../carpeta-docs.md) — `reports/rendimiento/estres_2026-11-29.md` y `reports/rendimiento/estres_2026-11-29/`
* [Compatibilidad (Markdown y capturas)](../carpeta-docs.md) — `reports/compatibilidad/compatibilidad_2026-11-29.md`
* [Seguridad (Markdown y anexos)](../carpeta-docs.md) — `reports/seguridad/seguridad_2026-11-29.md`
* [Usabilidad RU-01: guion, cuestionario y plantilla (Markdown)](../carpeta-docs.md) — `reports/usabilidad/guion_usabilidad.md`, `reports/usabilidad/cuestionario_SUS.md` y `reports/usabilidad/usabilidad_2026-11-29.md`
* [Scripts de las pruebas](../carpeta-docs.md) — `tests/carga/locustfile.py` y `tests/e2e/recorrido.mjs`
