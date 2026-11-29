# Informe de compatibilidad (CP-COM-01 a CP-COM-04) · 29/11/2026

Tarea 1813 del ciclo 7 ampliado (RD-36), fase B del Plan de Pruebas v1.0. Responsable: Sergio Meneses (Diseñador).
Versión probada: la versión final congelada el 29/11 a las 03:45 (commit integrado `e93c02b`, API `v0.6.0`),
levantada con `scripts/arrancar_demo.sh` (SQLite, motor del asistente por reglas, modelo `prostate_mri_anatomy` 0.3.6).
Caso usado: `prostate_13` de Task05_Prostate (público) con su máscara de referencia; los archivos se pasan por ruta y
no se copian al repositorio. Uso académico y no diagnóstico.

## Resumen

| Caso | Qué se prueba | Resultado |
|---|---|---|
| CP-COM-01 | Recorrido CU01 a CU06 en Chromium, Firefox y WebKit, a 1280×720, 1366×768 y 1920×1080 | **Pasa con observaciones** en Chromium y Firefox (6 de 6 combinaciones completan el recorrido; a 1280×720 el botón «Cargar estudio» queda tapado en parte, D-01). **WebKit no se pudo ejecutar** en este equipo (desviación DV-01) |
| CP-COM-02 | Microsoft Edge, recorrido a mano | **Pendiente, a cargo del equipo** (no hay Edge en este equipo) |
| CP-COM-03 | Windows 11 con WSL2 | **Pendiente, a cargo del equipo** (este equipo es Arch Linux) |
| CP-COM-04 | Suite del backend con Python 3.11 y 3.12; PostgreSQL 16 | **Pasa** con Python 3.11 y 3.12 (391 pasan, 13 omitidas, 0 fallan en ambas). **PostgreSQL 16 no está instalado**: las 13 pruebas que lo necesitan quedan omitidas (desviación DV-02) |

Ningún defecto encontrado impide la demostración.

## Ambiente

| Elemento | Versión |
|---|---|
| Sistema | Arch Linux, núcleo 7.3.6 (no es Ubuntu: Playwright usa sus versiones de respaldo para Ubuntu 24.04) |
| Node | 24.21.0 |
| Playwright | 1.65.1 (`tests/e2e/package.json`) |
| Chromium | 159.0.8154.6 (Chrome for Testing, sin interfaz) |
| Firefox | 159.0 (versión de Playwright, sin interfaz) |
| WebKit | 27.2 (versión de Playwright `webkit-2388`): descargado, no se puede lanzar |
| Python | 3.12.14 (entorno del proyecto) y 3.11.18 (entorno temporal con `uv venv -p 3.11`) |
| Base de datos | SQLite (la de la demostración); PostgreSQL 16 no instalado |

## CP-COM-01 · Navegadores y resoluciones

Script: `tests/e2e/recorrido.mjs` (ver `tests/e2e/README.md`). Cada combinación crea su propia cuenta con alias
aleatorio y su propio estudio, y revisa 16 pasos: acceso (CU01), carga NIfTI con referencia (CU02), procesar (CU03),
ROI 2D con Dice, aviso no diagnóstico e interruptor «Mostrar ROI» (CU04), vista 3D, descarga del `.zip`, asistente
que responde sobre el Dice y rechaza la pregunta clínica (CU06), «Mis estudios» (CU05), consola sin errores y que
«Cargar estudio», «Procesar» y «Descargar resultado» no queden tapados por otro elemento.

### Matriz

| Navegador | Resolución | Pasos que pasan | Resultado | Tiempo del recorrido | Defectos | Captura de la ROI |
|---|---|---:|---|---:|---|---|
| Chromium 159 | 1280×720 | 15 de 16 | Pasa con observaciones | 34 s | D-01, D-02 | [roi_chromium_1280x720.png](capturas/roi_chromium_1280x720.png) |
| Chromium 159 | 1366×768 | 16 de 16 | Pasa | 37 s | | [roi_chromium_1366x768.png](capturas/roi_chromium_1366x768.png) |
| Chromium 159 | 1920×1080 | 16 de 16 | Pasa | 35 s | D-03 | [roi_chromium_1920x1080.png](capturas/roi_chromium_1920x1080.png) |
| Firefox 159 | 1280×720 | 15 de 16 | Pasa con observaciones | 35 s | D-01, D-02 | [roi_firefox_1280x720.png](capturas/roi_firefox_1280x720.png) |
| Firefox 159 | 1366×768 | 16 de 16 | Pasa | 28 s | | [roi_firefox_1366x768.png](capturas/roi_firefox_1366x768.png) |
| Firefox 159 | 1920×1080 | 16 de 16 | Pasa | 26 s | D-03 | [roi_firefox_1920x1080.png](capturas/roi_firefox_1920x1080.png) |
| WebKit 27.2 | 1280×720 | No se lanzó | No ejecutado (DV-01) | | | |
| WebKit 27.2 | 1366×768 | No se lanzó | No ejecutado (DV-01) | | | |
| WebKit 27.2 | 1920×1080 | No se lanzó | No ejecutado (DV-01) | | | |

En las seis combinaciones que corrieron, la ROI de `prostate_13` muestra Dice 0,901 e IoU 0,820, igual en los dos
navegadores; la descarga se llama `EST-xxxx_trabajo-n.zip`; la vista 3D dibuja su lienzo; el asistente rechaza
«¿Tengo cáncer de próstata?» con el texto fijo, y no hubo errores en la consola. Las capturas son de la ventana
(no de la página completa), reducidas a 800 px de ancho y 64 colores.

## CP-COM-04 · Python y base de datos

Misma suite (`pytest` desde la raíz: `tests/` y `backend/tests/`) sobre la versión integrada.

| Configuración | Pasan | Omitidas | Fallan | Tiempo | Prueba con el modelo real (`test_procesamiento_real.py`, `prostate_13`) |
|---|---:|---:|---:|---:|---|
| Python 3.12.14 (entorno del proyecto) | 391 | 13 | 0 | 22,8 s | Pasa (13,4 s) |
| Python 3.11.18 (`uv venv -p 3.11` + `uv pip install -e "backend[dev]"`, torch 2.5.1 CPU, MONAI 1.4.0) | 391 | 13 | 0 | 22,5 s | Pasa (13,7 s) |

Las 13 omitidas son las mismas en las dos versiones: pruebas de migración, integración de carga y cola de
procesamiento que piden `PROSTA_TEST_DATABASE_URL` (PostgreSQL), y la del modelo real, que pide pesos y caso
(`PROSTA_TEST_MODELO_DIR` y `PROSTA_TEST_CASO`); esa última se corrió aparte con los pesos y pasó en ambas.

## Defectos

Se registran para el LOGD; no se corrigen aquí (decide Yimis en la 1818, RD-27).

| ID | Severidad | Dónde | Descripción | Cómo se reproduce | Impide la demostración |
|---|---|---|---|---|---|
| D-01 | Media | «Cargar estudio» a 1280×720 (Chromium y Firefox) | El botón flotante «¿Necesitas ayuda?» (`.asistente-abrir`, fijo a 84 px del borde inferior) tapa la mitad inferior del botón «Cargar estudio» cuando la página está bajada hasta el final: el botón queda en y 572 a 616 y el flotante en y 592 a 636, casi en la misma columna. Al pulsar en el centro se abre el asistente en lugar de cargar el estudio. Solo quedan unos 20 px del botón a la vista | Ventana de 1280×720, «Cargar estudio», elegir imagen y referencia, bajar hasta el final y pulsar el centro del botón | No: se puede pulsar la franja superior o subir un poco la página; a 1366×768 y 1920×1080 no pasa |
| D-02 | Baja | Panel «¿Qué estoy viendo?» de la ROI a 1280×720 | El mismo botón flotante tapa el valor de «Tiempo total» en la primera pantalla (se ve en `roi_*_1280x720.png`) | Ventana de 1280×720, abrir la ROI de un estudio completado | No: al desplazar la página el valor se ve |
| D-03 | Baja (estética) | Todas las páginas a 1920×1080 | El contenido (`main`, `max-width: 1280px`) queda pegado a la izquierda y deja vacío un tercio de la pantalla a la derecha, mientras el encabezado ocupa todo el ancho | Ventana de 1920×1080, cualquier página | No |

## Desviaciones

| ID | Desviación | Efecto | Qué falta |
|---|---|---|---|
| DV-01 | WebKit no se puede lanzar en Arch Linux: la versión de respaldo de Playwright para Ubuntu 24.04 pide `libicu*.so.74`, `libxml2.so.2`, `libjxl.so.0.8`, `libbacktrace.so.0` y `libWPEWebKit-2.0.so.1`, que este sistema no tiene (trae ICU 78 y libxml2 16, incompatibles); `playwright install-deps` solo funciona con apt y pide `sudo` | No hay evidencia del motor de Safari | Correr `node recorrido.mjs --navegadores webkit …` en Ubuntu 24.04 o en macOS (queda a cargo del equipo) |
| DV-02 | PostgreSQL 16 no está instalado en este equipo | 13 pruebas omitidas por falta de `PROSTA_TEST_DATABASE_URL`; la demostración usa SQLite | Correr la suite con PostgreSQL 16 y `PROSTA_TEST_DATABASE_URL` (ver `backend/tests/integracion/README.md`) |
| DV-03 | CP-COM-02 (Edge a mano) y CP-COM-03 (Windows 11 con WSL2) no se pueden hacer en este equipo | Sin resultado; no se registra ninguno | Pendientes, a cargo del equipo, con la misma lista de pasos del recorrido |

## Pendientes, a cargo del equipo

- **CP-COM-02:** recorrido a mano en Microsoft Edge (CU01 a CU06 con `prostate_13`), anotando resultado y captura de la ROI.
- **CP-COM-03:** instalación según `docs/entorno_desarrollo.md` y recorrido en Windows 11 con WSL2.
- **WebKit (DV-01)** y **PostgreSQL 16 (DV-02)** en un equipo que los tenga.

## Cómo repetirlo

1. Levantar la versión con `scripts/arrancar_demo.sh` (puerto libre, `PROSTA_SECRET_KEY` de 32 caracteres o más).
2. `cd tests/e2e && npm install && npx playwright install chromium firefox webkit`.
3. `node recorrido.mjs --url http://localhost:<puerto> --imagen <…>/imagesTr/prostate_13.nii.gz --referencia <…>/labelsTr/prostate_13.nii.gz --navegadores chromium,firefox,webkit --resoluciones 1280x720,1366x768,1920x1080 --capturas ../../reports/compatibilidad/capturas`.
4. Python 3.11: `uv venv -p 3.11 <carpeta temporal>`, `uv pip install --python <carpeta>/bin/python -e "backend[dev]"` desde la raíz, y `pytest` desde la raíz con ese intérprete.
