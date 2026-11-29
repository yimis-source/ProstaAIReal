# Regresión final tras las correcciones de la 1818 (CP-REG-01, CP-REG-03, CP-REG-04, CP-REG-05) · 29/11/2026

Tarea 1818 del ciclo 7 ampliado (RD-36), fase B del Plan de Pruebas v1.0. Responsable: Fernando Angulo (Tester).
Uso académico y experimental; los resultados de Prosta-AI no son un diagnóstico. Solo casos públicos de MSD Task05;
los pesos y los datos se leen desde su carpeta local y no se copian.

| Dato | Valor |
|---|---|
| Fecha | 29/11/2026, de 04:38 a 04:44 |
| Commit probado | `fc70c4d`, integración local de `desarrollo` con las ramas de Yimis, Yeison, Juan y Sergio; incluye las correcciones de la 1818 (H1 versión 0.7.0, H2 menú, D-01 a D-03 del botón del asistente); API `0.7.0` |
| Equipo y SO | AMD Ryzen 5 5600G (12 hilos), 30,7 GB de RAM, sin GPU (inferencia en CPU); Arch Linux, núcleo 7.3.6 |
| Casos ejecutados | CP-REG-01 (suite completa), CP-REG-03 (evaluación del modelo), CP-REG-04 (humo), CP-REG-05 (instalación y compilación de la interfaz) |
| Resultado | **Los cuatro pasan** |
| Versiones | `reports/pruebas/versiones_2026-11-29.txt` (el mismo entorno de la 1810) |

## Resultado por caso

| Caso | Criterio | Resultado |
|---|---|---|
| CP-REG-01 | Suite completa con PostgreSQL y el modelo real, sin fallos | **Pasa**: 404 pasan, 0 omitidas, 0 fallan (27 s) |
| CP-REG-03 | Dice medio sobre los 5 casos de prueba = 0,8925 ± 0,005 | **Pasa**: Dice medio **0,8925** ± 0,0340 (desviación entre casos) |
| CP-REG-04 | Recorrido CU01 a CU06 con el modelo real en < 5 min, aviso visible | **Pasa**: 16 de 16 pasos en 26 s a 1366×768; también 16 de 16 a 1280×720 |
| CP-REG-05 | `npm ci && npm run build` sin errores | **Pasa**: 66 paquetes, compilación en 1,4 s |

### CP-REG-01 · Suite completa

Desde la raíz de la versión final, con el entorno creado desde cero en la 1810 (`uv sync --extra dev --locked`):

```bash
PROSTA_TEST_DATABASE_URL=postgresql+psycopg://prosta@localhost:5495/prosta_ai_pruebas \
PROSTA_TEST_MODELO_DIR=<carpeta de pesos> \
PROSTA_TEST_CASO=<Task05_Prostate>/imagesTr/prostate_13.nii.gz \
  python -m pytest -q -p no:cacheprovider -rs
```

- PostgreSQL 18.7 local en el puerto 5495, base aparte `prosta_ai_pruebas` (las pruebas hacen `upgrade` y
  `downgrade` de Alembic en cada caso).
- **404 pasan, 0 omitidas, 0 fallan** en 27,1 s. Solo 4 avisos de obsolescencia de bibliotecas (SWIG y
  `anyio.abc.BlockingPortal`), que no son de Prosta-AI.
- Las 13 pruebas que se omiten sin estas variables (integración, migración en PostgreSQL, cola con dos procesos
  y la del modelo real; sin variables quedan 391 pasan y 13 omitidas) corrieron todas.

### CP-REG-03 · Evaluación del modelo

`python -m entrenamiento.evaluar --modelo prostate_mri_anatomy --directorio-modelos <pesos> --datos <Task05_Prostate>
--dispositivo cpu --salida <carpeta temporal>`, la misma ruta de inferencia de la aplicación (`build_pipeline`).
Modelo `prostate_mri_anatomy` 0.3.6, SHA-256 de los pesos `3c18e4c6…49dda696d`, división
`entrenamiento/division_task05.json` (huella `728fae869f02e7c7…`), 64 s en total.

| Caso | Dice | IoU | HD95 (mm) | Distancia media (mm) | Tiempo (s) |
|---|---:|---:|---:|---:|---:|
| prostate_13 | 0,9012 | 0,8201 | 3,60 | 1,03 | 14,6 |
| prostate_17 | 0,9097 | 0,8344 | 3,54 | 0,80 | 14,4 |
| prostate_28 | 0,8320 | 0,7123 | 5,69 | 2,01 | 8,9 |
| prostate_34 | 0,9105 | 0,8356 | 4,00 | 1,15 | 10,1 |
| prostate_44 | 0,9090 | 0,8332 | 3,60 | 0,86 | 13,7 |
| **Media ± desv.** | **0,8925 ± 0,0340** | **0,8071 ± 0,0534** | **4,09 ± 0,92** | **1,17 ± 0,49** | 12,3 ± 2,6 |

El Dice medio es **igual** al del ciclo 5 (0,8925): las correcciones de la 1818 no tocaron el pipeline. Sigue por
encima de la meta de RF-24 (0,80). CSV: `reports/pruebas/regresion_2026-11-29_evaluacion_prueba.csv`.

### CP-REG-04 · Humo

Modo demo (`scripts/arrancar_demo.sh`, SQLite temporal, asistente por reglas, modelo real) con la interfaz recién
compilada en CP-REG-05, y `tests/e2e/recorrido.mjs` en Chromium 159.0.8154.6:

| Resolución | Pasos | Duración | Notas |
|---|---|---|---|
| 1366×768 | 16 de 16 | 26 s | Aviso no diagnóstico visible en la ROI; descarga `EST-0001_trabajo-1.zip`; sin errores de consola |
| 1280×720 | 16 de 16 | 26 s | «Cargar estudio», «Procesar» y «Descargar resultado» sin tapar: D-01 a D-03 corregidos |

Verificación de H1 y H2: `/api/salud` y la interfaz muestran `0.7.0`; con la sesión iniciada el menú es Inicio,
Cargar estudio, Mis estudios y Asistente, sin «Acceso»; 0 errores de consola. Además, el mismo recorrido pasó 16 de
16 en la recuperación de CP-EST-04 (28 s, contra la API sobre PostgreSQL).

### CP-REG-05 · Instalación y compilación

Copia limpia de `frontend/` sin `node_modules` ni `dist`, Node 24.21.0: `npm ci` instala 66 paquetes y `vite build`
5.4.21 termina en 1,4 s con los mismos tres archivos de la 1810 (mismos nombres con su huella). Solo el aviso conocido
del tamaño del fragmento `Visor3D` (three.js).

## Estado de los hallazgos y defectos de esta noche

| Id | Origen | Severidad | Estado |
|---|---|---|---|
| H1 | Humo sobre `e93c02b`: versión `v0.6.0` | Baja | **Cerrado** (verificado en CP-REG-04) |
| H2 | Humo sobre `e93c02b`: «Acceso» con sesión | Baja | **Cerrado** (verificado en CP-REG-04) |
| D-01 a D-03 | Compatibilidad: botón del asistente a 1280×720 | (informe de compatibilidad) | **Cerrados** (recorrido a 1280×720 sin elementos tapados) |
| D-SEG-01 a D-SEG-04 | Seguridad (intentos de acceso, cabeceras, `/docs` expuesto, DoS de starlette y python-multipart) | Media y Baja | **Riesgos residuales** por decisión de Yimis en la 1818; no se volvieron a probar |
| D-REN-01 | Carga (1815): la carga de un estudio bloquea la API unos 5 s | Media | **Abierto**, lo decide Yimis |
| D-EST-01 | Estrés (1816): trabajo en curso colgado si se cae PostgreSQL | Media | **Abierto**, lo decide Yimis |
| D-EST-02 | Estrés (1816): memoria con subidas grandes simultáneas | Baja | **Abierto**, lo decide Yimis |

La regresión no encontró defectos nuevos.

## Conclusión

Frente al criterio del plan, la versión final `fc70c4d` **pasa la regresión**: suite completa 404 de 404 con
PostgreSQL y el modelo real, Dice medio 0,8925 sin cambios, humo completo en 26 s y la interfaz se instala y compila
desde cero. Las correcciones de la 1818 (H1, H2 y D-01 a D-03) quedan verificadas y no rompieron nada. Quedan
abiertos D-REN-01 y D-EST-01 (Media) y D-EST-02 (Baja), de las pruebas de carga y estrés, para la decisión de Yimis;
ninguno impide la demostración con un usuario a la vez.

Todo lo que se levantó (API, demo, `vite preview`, PostgreSQL y Locust) quedó apagado, y las carpetas temporales con
datos y archivos sintéticos se borraron.

## Regresión tras D-REN-01

Yimis aprobó en la 1818 corregir D-REN-01, y Yeison lo corrigió (`64cac1c`): la carga del estudio corre en un hilo y
no bloquea la API, con la prueba nueva `backend/tests/api/test_carga_no_bloquea.py`. Frente a `fc70c4d`, la nueva
versión final cambia solo `backend/prosta_ai/api/estudios.py` y agrega esa prueba. D-EST-01 y D-EST-02 quedan como
riesgos residuales, sin corregir.

| Dato | Valor |
|---|---|
| Commit probado | `c51cfc6`, integración local de las ramas con la corrección de D-REN-01; API `0.7.0` |
| Equipo y SO | AMD Ryzen 5 5600G (12 hilos), 30,7 GB de RAM, sin GPU; Arch Linux, núcleo 7.3.6 |
| Ambiente | Entorno del backend nuevo con `uv sync --extra dev --locked` (las mismas versiones de `versiones_2026-11-29.txt`), PostgreSQL 18.7 nuevo en el puerto 5495, Node 24.21.0, Chromium 159.0.8154.6 |
| Casos ejecutados | CP-REG-01, CP-REG-04, CP-REG-05 |
| Resultado | **Los tres pasan** |

| Caso | Criterio | Resultado |
|---|---|---|
| CP-REG-01 | Suite completa con PostgreSQL (`prosta_ai_pruebas`) y el modelo real, sin fallos | **Pasa**: **405 pasan, 0 omitidas, 0 fallan** (25,6 s). Una más que en `fc70c4d`: la nueva `test_carga_no_bloquea.py`, que también pasa sola. Sin las variables: 392 pasan y 13 omitidas, como indica el equipo |
| CP-REG-04 | Recorrido CU01 a CU06 con el modelo real en < 5 min, aviso visible | **Pasa**: modo demo con la interfaz recién compilada, Chromium a 1366×768, **16 de 16 pasos en 26 s**, aviso no diagnóstico visible, descarga `EST-0001_trabajo-1.zip`, 0 errores de consola |
| CP-REG-05 | `npm ci && npm run build` sin errores | **Pasa**: 66 paquetes, 74 módulos, compilación en 1,4 s; los mismos tres archivos con la misma huella que en `fc70c4d` (la corrección no toca la interfaz) |

CP-REG-03 no se repitió: la corrección no toca el pipeline ni el modelo, así que el Dice medio de 0,8925 medido sobre
`fc70c4d` sigue valiendo.

Las pruebas de carga CP-CAR-01 y CP-CAR-02 se repitieron sobre `c51cfc6` y pasan: p95 de la consulta de estado de 23
ms en ambas y `/api/salud` con una espera máxima de 1,7 ms durante una carga (ver `carga_2026-11-29.md`).
**D-REN-01 queda cerrado.**

**Conclusión:** la versión final `c51cfc6` pasa la regresión: 405 de 405 con PostgreSQL y el modelo real, humo
completo en 26 s y la interfaz se instala y compila desde cero. Siguen abiertos como riesgos residuales D-EST-01
(Media) y D-EST-02 (Baja), por decisión de Yimis. Todo lo levantado quedó apagado y las carpetas temporales se
borraron.
