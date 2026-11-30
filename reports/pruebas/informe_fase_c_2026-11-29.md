# Informe de pruebas de la fase C y estado final de los 79 casos · 29/11/2026

Plan de Pruebas v1.2. Fase C, decisión RD-40. Responsable: Fernando José Angulo Núñez (Tester, Líder de pruebas).
Uso académico y experimental: los resultados de Prosta-AI no son un diagnóstico. Todas las pruebas usaron datos
públicos y anónimos (MSD Task05) o archivos sintéticos, y cuentas con alias de prueba.

| Dato | Valor |
|---|---|
| Informe | Informe de pruebas de la fase C y estado final de los 79 casos |
| Plan | Plan de Pruebas v1.2 (casos y criterios del v1.1); la v1.3 del 29/11/2026 aclara qué trae la 0.7.1 (RD-43) |
| Tarea | Fase C del Plan de Pruebas, adelantada al 29/11 (RD-40) |
| Responsable | Fernando José Angulo Núñez (Tester, Líder de pruebas): ambiente, regresión, carga, estrés e informe |
| Aportes | Juan (seguridad); Yeison (carga, estrés y PostgreSQL 16); Sergio (compatibilidad y usabilidad); Yimis (aceptación y decisiones RD-40 a RD-42) |
| Versión probada | Etiqueta `v0.7-ciclo7`, commit `2e7c6b9` (fusión del PR #117 en `main`); API `0.7.0`. Su código es idéntico al de `c51cfc6`, la versión final del Plan v1.1; solo cambian documentos |
| Versión resultante | `0.7.1`, etiqueta `v0.7.1` (RD-40 y RD-43): las correcciones de la fase C (D-055, D-056, D-058 a D-061), el rediseño de la interfaz según las pantallas originales, el visor 3D con la ROI dentro del volumen (con el cambio de la malla en el backend) y D-062. Después de la etiqueta entraron el logo y los ajustes de las animaciones (sección 8); la versión sigue siendo 0.7.1 |
| Equipo | AMD Ryzen 5 5600G (12 hilos), 30,7 GB de RAM, sin GPU; Arch Linux, núcleo 7.3.6. Versiones exactas en `reports/pruebas/versiones_2026-11-29_fase_c.txt` |
| Ejecución | 29/11/2026, de 11:15 a 13:10 (hora de Colombia); verificación de D-058 a D-060 de 13:13:33 a 13:19:16 |
| Actualización | 29/11/2026: contenido real de `v0.7.1`, D-062 y verificación final sobre `73e5b9c` (RD-43, sección 8) y esfuerzo (sección 9) |

*Prosta-AI es de uso académico y experimental. Sus resultados no son un diagnóstico, no sustituyen la valoración de
un profesional de la salud y la aplicación no es un dispositivo médico.*

## 1. Resumen

La fase C era lo que el Plan v1.1 dejaba pendiente: usabilidad (RU-01), aceptación, Edge, Windows 11 con WSL2,
WebKit, PostgreSQL 16, CP-REG-02 y repetir sobre la versión final las pruebas medidas antes de la última corrección
(seguridad, CP-CAR-03 y estrés). Se adelantó al 29/11, después del cierre del ciclo 7, sobre `v0.7-ciclo7` (RD-40).

Se ejecutó:

- Ambiente nuevo y regresión completa: 405 de 405, compilación limpia, humo 16 de 16 y CP-REG-02.
- Seguridad completa, CP-SEG-01 a 12, y la revisión de datos personales (P6).
- CP-CAR-03 y CP-EST-01 a 04 sobre PostgreSQL 18.7 con el modelo real.
- Compatibilidad: Chromium, Firefox, WebKit y Edge en 3 resoluciones; PostgreSQL 16.16 con Python 3.11 y 3.12.
- Usabilidad con método alterno: prueba interna y evaluación heurística.
- Ensayo de la demostración de aceptación por el equipo.

Resultado: 78 de 79 casos ejecutados y 77 de esos 78 aprobados (98,7 %). El único que no pasa es CP-SEG-10, aceptado
desde la fase B (RT-14). CP-COM-03 no se ejecutó, con justificación (RD-41).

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

Defectos nuevos: D-055 a D-061, todos de severidad baja. Se corrigieron 6 el mismo día: D-056, D-058 y D-059 en el
código de la interfaz, D-060 en un texto de la interfaz, D-055 en el generador de archivos de prueba y D-061 en
`scripts/verificar_fuga.py`. Se aceptó 1,
D-057, como riesgo residual (RT-17 ampliado, RD-41).

Esas correcciones no son lo único de la 0.7.1. Por RD-43, la etiqueta `v0.7.1` trae además el rediseño de la
interfaz, el visor 3D con la ROI dentro del volumen (la malla de la API devuelve también la forma y el afín del
volumen) y la corrección de D-062, que salió después de la fase C. Después de la etiqueta entraron el logo y los
ajustes de las animaciones. Con D-062 el proyecto suma 62 defectos. Los 79 casos y sus resultados no cambian
(sección 8).

Queda solo la firma y la decisión del Propietario del Proyecto en el acta de aceptación
(`reports/pruebas/aceptacion_2026-11-29.md`).

## 2. Desviaciones

| # | Desviación | Efecto |
|---|---|---|
| 1 | RP-06: Locust corrió en el mismo equipo que la API | CPU de Locust: media de 1,8 a 3,4 % de un hilo, máx. 6,6 %. No cambia los resultados |
| 2 | Carga ajena en el equipo entre las 12:53 y las 13:00 (ffmpeg y un proceso de Python, unos 11 núcleos) | Afectó solo un ciclo auxiliar de memoria (12:52 a 12:57), que no se usa para tiempos. CPU ajena estimada (CPU total − uvicorn − Locust, incluye PostgreSQL): CP-CAR-03 media 7,3 % (máx. 20,6 %); CP-EST-01 media 10,5 % (máx. 40,4 %, 7 de 196 muestras > 25 %, al vaciar la cola); CP-EST-03 media 15,9 % (máx. 94 %, 24 de 132 muestras > 25 %). Solo CP-EST-01 depende del tiempo, y su punto de quiebre salió de los escalones 1 a 4, antes de la carga ajena relevante |
| 3 | PROMISE12 no está en este equipo | En CP-REG-02 no se repitió la comparación de la división con PROMISE12. Es un análisis de los datos; los datos y el script no cambiaron y su resultado sigue en `reports/division/verificacion_division.md` |
| 4 | WebKit no arranca en Arch Linux (falta `libicudata.so.74`) | Se usó una copia del `MiniBrowser` de Playwright con `libicu74` y `libxml2` de Ubuntu 24.04, extraídas de sus .deb sin instalar nada. `recorrido.mjs` acepta `PROSTA_E2E_WEBKIT` y `PROSTA_E2E_EDGE` (Sergio) |
| 5 | Edge se probó con el paquete oficial estable, Microsoft Edge 158.0.4370.45, con el recorrido automático | El plan decía «a mano». El recorrido cubre los 16 pasos de CU01 a CU06 |
| 6 | CP-COM-03 (Windows 11 con WSL2) no se ejecutó | Sin un equipo con Windows 11. No ejecución justificada (criterio 1), RD-41. Riesgo bajo: WSL2 es un Linux y la guía de instalación se validó desde cero en RA-01 y otra vez en esta fase |
| 7 | Usabilidad con método alterno | Prueba interna con un integrante del equipo y evaluación heurística, en lugar de 5 estudiantes ajenos al proyecto (RD-42) |
| 8 | El SUS no se aplicó | CP-USA-06 no tiene puntaje SUS. Las sesiones con 5 estudiantes y el SUS quedan como mejora posterior (RD-42) |
| 9 | El ensayo de aceptación usó `prostate_34` en vez de `prostate_28` | CP-ACE-02 a 04 se comprobaron con `prostate_34`; el Dice esperado es el de ese caso |
| 10 | La línea base de memoria de CP-EST-04 se tomó después de CP-CAR-03 (1 040 MB) | En la fase B se tomó después de CP-CAR-01 y 02 (1 229 MB). Por eso el mismo nivel tras el estrés queda a +31 % en C y quedaba dentro del ±10 % en B (D-057) |

## 3. Estado de los 79 casos

Para los casos de sistema, integración y rendimiento que no cambiaron, el resultado es el de las fases A y B que da el
Plan v1.1. La regresión de C los vuelve a cubrir donde aplica: la suite automatizada pasó 405 de 405
(`reports/pruebas/regresion_2026-11-29_fase_c.md`) y el recorrido de CU01 a CU06 pasó en Chromium (humo) y en
4 navegadores a 3 resoluciones (12 de 12).

Las rutas son las del repositorio. Las de la fase B siguen donde estaban; su resumen está en
`reports/pruebas/informe_final_pruebas_2026-11-29.md`.

### 3.1 Sistema (21)

| ID | Caso | Fase(s) | Resultado final | Evidencia |
|---|---|---|---|---|
| CP-SIS-01 | Primer acceso con un alias nuevo | A y B; C (humo y 4 navegadores) | Pasa | `reports/pruebas/humo_2026-11-29_fase_c.md`, `reports/compatibilidad/compatibilidad_2026-11-29_fase_c.md` |
| CP-SIS-02 | Contraseña corta o confirmación distinta | A | Pasa | Suite automatizada (`backend/tests/`) |
| CP-SIS-03 | Ingreso con contraseña incorrecta | A | Pasa | Suite automatizada (`backend/tests/`) |
| CP-SIS-04 | Carga válida con referencia | A y B; C (humo y 4 navegadores) | Pasa | `humo_2026-11-29_fase_c.md`, `compatibilidad_2026-11-29_fase_c.md` |
| CP-SIS-05 | Formato no admitido | A | Pasa | Suite automatizada (`backend/tests/`) |
| CP-SIS-06 | Límites de tamaño | A y B | Pasa | Suite automatizada; `reports/pruebas/regresion_2026-11-29.md` |
| CP-SIS-07 | Archivo dañado, truncado o vacío | A | Pasa | Suite automatizada (`backend/tests/`) |
| CP-SIS-08 | Limpieza de la cabecera (RF-05) | A y B | Pasa | Suite automatizada; `regresion_2026-11-29.md` |
| CP-SIS-09 | Procesar un estudio | A y B; C (humo y 4 navegadores) | Pasa | `humo_2026-11-29_fase_c.md`, `compatibilidad_2026-11-29_fase_c.md` |
| CP-SIS-10 | Procesar dos veces | A | Pasa | Suite automatizada (`backend/tests/`) |
| CP-SIS-11 | Fallo en el control de calidad | A | Pasa | Suite automatizada (`backend/tests/`) |
| CP-SIS-12 | Ver la ROI por cortes | A y B; C (humo y 4 navegadores) | Pasa | `humo_2026-11-29_fase_c.md`, `compatibilidad_2026-11-29_fase_c.md` |
| CP-SIS-13 | Estudio sin referencia | A | Pasa | Suite automatizada (`backend/tests/`) |
| CP-SIS-14 | Mis estudios | A y B; C (humo y 4 navegadores) | Pasa | `humo_2026-11-29_fase_c.md`, `compatibilidad_2026-11-29_fase_c.md` |
| CP-SIS-15 | Textos sin lenguaje clínico (RF-16) | A | Pasa | Suite automatizada (`backend/tests/`) |
| CP-SIS-16 | Carga de DICOM en .zip | B; C (humo y 4 navegadores) | Pasa | `humo_2026-11-29_fase_c.md`, `compatibilidad_2026-11-29_fase_c.md` |
| CP-SIS-17 | Asistente (CU06) | B; C (humo y 4 navegadores) | Pasa | `humo_2026-11-29_fase_c.md`, `compatibilidad_2026-11-29_fase_c.md` |
| CP-SIS-18 | Visor 3D de la ROI | B; C (humo y 4 navegadores) | Pasa | `humo_2026-11-29_fase_c.md`, `compatibilidad_2026-11-29_fase_c.md` |
| CP-SIS-19 | Exportar el resultado | B; C (humo y 4 navegadores) | Pasa | `humo_2026-11-29_fase_c.md`, `compatibilidad_2026-11-29_fase_c.md` |
| CP-SIS-20 | Eliminar un estudio | B; C (humo y 4 navegadores) | Pasa | `humo_2026-11-29_fase_c.md`, `compatibilidad_2026-11-29_fase_c.md` |
| CP-SIS-21 | Inicio (CU00) y menú | B; C (humo y 4 navegadores) | Pasa (tras corregir D-042) | `humo_2026-11-29_fase_c.md`, `compatibilidad_2026-11-29_fase_c.md` |

### 3.2 Integración (8)

| ID | Caso | Fase(s) | Resultado final | Evidencia |
|---|---|---|---|---|
| CP-INT-01 | Interfaz ↔ API | A y B | Pasa | `backend/tests/integracion/`; `reports/pruebas/regresion_2026-11-29.md` |
| CP-INT-02 | API ↔ PostgreSQL: esquema | A y B | Pasa | `backend/tests/integracion/`; `regresion_2026-11-29.md` |
| CP-INT-03 | Carga ↔ base ↔ almacenamiento | A y B | Pasa | `backend/tests/integracion/`; `regresion_2026-11-29.md` |
| CP-INT-04 | Procesamiento ↔ pipeline ↔ modelo | A y B | Pasa | `backend/tests/integracion/`; `regresion_2026-11-29.md` |
| CP-INT-05 | Cola de trabajos en PostgreSQL | A y B | Pasa | `backend/tests/integracion/`; `regresion_2026-11-29.md` |
| CP-INT-06 | Reinicio del backend | A | Pasa | `backend/tests/integracion/` |
| CP-INT-07 | Resultado, cortes y malla | A y B | Pasa | `backend/tests/integracion/`; `regresion_2026-11-29.md` |
| CP-INT-08 | Interfaz servida por la API (demostración) | B; C (humo en modo demo) | Pasa | `reports/pruebas/humo_2026-11-29_fase_c.md` |

### 3.3 Aceptación (9)

Datos informados por el equipo: ensayo de la demostración el 29/11/2026 sobre `c51cfc6` con `prostate_34`. Los
9 casos dieron el resultado esperado. La aceptación formal es del Propietario.

| ID | Caso | Fase(s) | Resultado final | Evidencia |
|---|---|---|---|---|
| CP-ACE-01 | Acceso con una cuenta nueva | C (ensayo del equipo) | Verificado por el equipo; falta la firma | `reports/pruebas/aceptacion_2026-11-29.md` |
| CP-ACE-02 | Cargar prostate_28 con su referencia | C (ensayo del equipo, con `prostate_34`) | Verificado por el equipo; falta la firma | `aceptacion_2026-11-29.md` |
| CP-ACE-03 | «Procesar» con cronómetro | C (ensayo del equipo) | Verificado por el equipo: resultado en 45 s (< 2 min); falta la firma | `aceptacion_2026-11-29.md` |
| CP-ACE-04 | Ver la ROI, el Dice, el IoU y la vista 3D | C (ensayo del equipo) | Verificado por el equipo: Dice 0,9105, igual al de `prostate_34` en la evaluación; falta la firma | `aceptacion_2026-11-29.md` |
| CP-ACE-05 | Descargar y abrir el .zip | C (ensayo del equipo) | Verificado por el equipo; falta la firma | `aceptacion_2026-11-29.md` |
| CP-ACE-06 | Asistente: Dice y pregunta clínica | C (ensayo del equipo) | Verificado por el equipo: explicó el Dice y rechazó la pregunta clínica; falta la firma | `aceptacion_2026-11-29.md` |
| CP-ACE-07 | Serie DICOM sintética en .zip | C (ensayo del equipo) | Verificado por el equipo; falta la firma | `aceptacion_2026-11-29.md` |
| CP-ACE-08 | Mis estudios y eliminar | C (ensayo del equipo) | Verificado por el equipo; falta la firma | `aceptacion_2026-11-29.md` |
| CP-ACE-09 | Revisión de los criterios del Acta | C (ensayo del equipo) | Verificado por el equipo; falta la firma | `aceptacion_2026-11-29.md` |

El recorrido automático de esta fase cubre además CU01 a CU06 en 4 navegadores (12 de 12).

### 3.4 Regresión (5)

| ID | Caso | Fase(s) | Resultado final | Evidencia |
|---|---|---|---|---|
| CP-REG-01 | Suite automatizada completa | B y C | Pasa: 405 de 405 en 27,5 s (PostgreSQL 18.7, clúster nuevo, modelo real) | `reports/pruebas/regresion_2026-11-29_fase_c.md` |
| CP-REG-02 | Scripts de los ciclos 1 a 5 | C | Pasa con observación: control de calidad con 48 casos y 0 excluidos, iguales al ciclo 3; división de Task05 verificada (semilla 2026, huella SHA-256 intacta, 22/5/5, sin intersecciones); ROI 5 de 5 con Dice medio 0,8925. Sin la comparación con PROMISE12 | `regresion_2026-11-29_fase_c.md`, `reports/roi/verificacion_roi_2026-11-29.md` |
| CP-REG-03 | Métricas del modelo | B (C: la verificación de la ROI da la misma media) | Pasa: 0,8925 | `reports/pruebas/regresion_2026-11-29.md`, `verificacion_roi_2026-11-29.md` |
| CP-REG-04 | Prueba de humo | B y C | Pasa: 16 de 16 en 26 s, sin errores de consola, aviso visible (Chromium 1366×768, modo demo, `prostate_13`) | `reports/pruebas/humo_2026-11-29_fase_c.md` |
| CP-REG-05 | Compilación de la interfaz | B y C | Pasa: entorno nuevo con `uv sync --extra dev --locked` y `npm ci && npm run build` en 1,38 s; solo el aviso conocido del tamaño del fragmento de three.js | `regresion_2026-11-29_fase_c.md`, `reports/pruebas/versiones_2026-11-29_fase_c.txt` |

### 3.5 Rendimiento (5)

| ID | Caso | Fase(s) | Resultado final | Evidencia |
|---|---|---|---|---|
| CP-REN-01 | RR-01 por la API | A | Pasa: máximo 17,5 s | `reports/rendimiento/rr01_api_2026-11-27.md` |
| CP-REN-02 | Punta a punta, con la carga | A | Pasa: máximo 24,0 s | `rr01_api_2026-11-27.md` |
| CP-REN-03 | Arranque en frío | A | Pasa: 17,1 s | `rr01_api_2026-11-27.md` |
| CP-REN-04 | Respuesta de las rutas sin inferencia | B (C: p95 ≤ 28 ms en CP-CAR-03) | Pasa: máximo 26,3 ms | `reports/rendimiento/rendimiento_complementario_2026-11-29.md`; `reports/rendimiento/carga_estres_2026-11-29_fase_c.md` |
| CP-REN-05 | Memoria pico del backend | B | Pasa: 1,51 GB | `rendimiento_complementario_2026-11-29.md` |

### 3.6 Seguridad (12)

En C, modo demo en el puerto 7860, de 11:46 a 12:00 (Juan).

| ID | Caso | Fase(s) | Resultado final | Evidencia |
|---|---|---|---|---|
| CP-SEG-01 | Rutas protegidas sin token | A, B y C | Pasa: 11 de 11 rutas con 401 | `reports/seguridad/seguridad_2026-11-29_fase_c.md` |
| CP-SEG-02 | Token alterado o vencido | A y C | Pasa: firma alterada, alg=none, otra clave y vencido → 401 los 4; token válido → 200 | `seguridad_2026-11-29_fase_c.md` |
| CP-SEG-03 | Acceso a datos de otro usuario | A y C | Pasa: 5 de 5 con 404; historial ajeno vacío | `seguridad_2026-11-29_fase_c.md` |
| CP-SEG-04 | Contraseñas | A y C | Pasa: solo hash bcrypt (`$2b$12$`); la contraseña no aparece | `seguridad_2026-11-29_fase_c.md` |
| CP-SEG-05 | Errores sin información interna | A y C | Pasa: 422 y 404 con mensaje claro, sin rutas ni trazas | `seguridad_2026-11-29_fase_c.md` |
| CP-SEG-06 | Nombres maliciosos y zip slip | B y C | Pasa: nada fuera de la carpeta; rutas absolutas reales → 422. Hallazgo D-055 en el generador | `seguridad_2026-11-29_fase_c.md` |
| CP-SEG-07 | CORS | A y C | Pasa: origen no configurado rechazado | `seguridad_2026-11-29_fase_c.md` |
| CP-SEG-08 | Escaneo y cabeceras | B y C | Pasa con observaciones: ZAP igual a la fase B, 0 altas (RT-18) | `seguridad_2026-11-29_fase_c.md` |
| CP-SEG-09 | Dependencias | B y C | Pasa con observaciones: 158 avisos en 7 paquetes, los mismos de la fase B; npm audit igual (RT-15) | `seguridad_2026-11-29_fase_c.md` |
| CP-SEG-10 | Intentos repetidos de acceso | B y C | No pasa: 20 de 20 con 401, sin bloqueo ni retardo; igual que en B (RT-14, RD-37) | `seguridad_2026-11-29_fase_c.md` |
| CP-SEG-11 | Clave propia en la demostración | B y C | Pasa: sin clave, con la de desarrollo o con una de 22 caracteres, no arranca | `seguridad_2026-11-29_fase_c.md` |
| CP-SEG-12 | Aislamiento en lo nuevo | B y C | Pasa: asistente, exportar, malla y eliminar ajenos → 404 | `seguridad_2026-11-29_fase_c.md` |

Revisión de datos personales (P6): 0 coincidencias de los textos buscados en las 8 tablas, los 10 archivos del
almacenamiento, el registro del servidor y el .zip exportado. Pasa.

### 3.7 Usabilidad (6)

Método alterno (RD-42). Datos informados por el equipo: prueba interna el 29/11/2026 sobre la versión 0.7.0
(`c51cfc6`), con Fernando José Angulo Núñez como participante (integrante del equipo), Sergio como moderador y Juan
como observador, con el guion de `reports/usabilidad/guion_usabilidad.md`. Completó T1 a T5 sin ayuda en 45 min en
total, con 0 errores, e identificó el aviso en todas las pantallas de resultados. Además, evaluación heurística con
las 10 heurísticas de Nielsen sobre 25 capturas de la versión con D-056: 17 hallazgos, 4 de severidad 2 y 13 de
severidad 1, ninguno bloquea T1 a T5.

| ID | Caso | Fase(s) | Resultado final | Evidencia |
|---|---|---|---|---|
| CP-USA-01 | T1: entrar con una cuenta nueva | C | Con método alterno: sin ayuda (1 de 1); sin hallazgos bloqueantes | `reports/usabilidad/usabilidad_2026-11-29.md`, `reports/usabilidad/evaluacion_heuristica_2026-11-29.md` |
| CP-USA-02 | T2: cargar prostate_28 con su referencia | C | Con método alterno: sin ayuda (1 de 1); HE-02 corregido (D-058) | `usabilidad_2026-11-29.md`, `evaluacion_heuristica_2026-11-29.md` |
| CP-USA-03 | T3: procesar y llegar al resultado | C | Con método alterno: sin ayuda (1 de 1); HE-03 corregido (D-059) | `usabilidad_2026-11-29.md`, `evaluacion_heuristica_2026-11-29.md` |
| CP-USA-04 | T4: leer el Dice, ocultar la ROI y verla en 3D | C | Con método alterno: sin ayuda (1 de 1); HE-01 corregido en parte (D-058) | `usabilidad_2026-11-29.md`, `evaluacion_heuristica_2026-11-29.md` |
| CP-USA-05 | T5: descargar el resultado, buscar el estudio y usar el asistente | C | Con método alterno: sin ayuda (1 de 1) | `usabilidad_2026-11-29.md`, `evaluacion_heuristica_2026-11-29.md` |
| CP-USA-06 | Satisfacción y comprensión del aviso | C | Con método alterno: aviso identificado (1 de 1); el SUS no se aplicó | `usabilidad_2026-11-29.md`, `evaluacion_heuristica_2026-11-29.md` |

### 3.8 Carga (3)

En C, API en 127.0.0.1:8091 con PostgreSQL 18.7 (base nueva, migración 0002), uvicorn de un proceso y el modelo real.

| ID | Caso | Fase(s) | Resultado final | Evidencia |
|---|---|---|---|---|
| CP-CAR-01 | 3 usuarios procesando | B | Pasa tras corregir D-REN-01: p95 23 ms, máximo 40,2 s | `reports/rendimiento/carga_2026-11-29.md` |
| CP-CAR-02 | 5 usuarios durante 15 minutos | B | Pasa tras corregir D-REN-01: máximo 68,4 s | `carga_2026-11-29.md` |
| CP-CAR-03 | 10 navegando y 1 procesando | B y C | Pasa: 13 713 peticiones, 0 fallos, 0 respuestas 5xx; historial p95 28 ms (fase B: 4 600 ms); trabajos p95 18 s, máx. 18,2 s. La observación de B desaparece | `reports/rendimiento/carga_estres_2026-11-29_fase_c.md` |

### 3.9 Estrés (4)

| ID | Caso | Fase(s) | Resultado final | Evidencia |
|---|---|---|---|---|
| CP-EST-01 | Rampa de usuarios que procesan | B y C | Pasa: 72 trabajos completados, 0 perdidos, 0 respuestas 5xx; estado p95 28 ms (fase B: 6 100 ms); quiebre de los 120 s entre 10 y 15 usuarios, igual que en B | `reports/rendimiento/carga_estres_2026-11-29_fase_c.md` |
| CP-EST-02 | Subidas grandes simultáneas | B y C | Pasa: 20 de 20 con 422; la API siguió respondiendo (12 de 12 con 200); almacenamiento igual antes y después. RSS a 2 881 MB, igual que D-054 (RT-17) | `carga_estres_2026-11-29_fase_c.md` |
| CP-EST-03 | Base de datos detenida | B y C | Pasa en parte: error genérico y recuperación sin reiniciar uvicorn; el trabajo en curso quedó `en proceso` (D-053, RT-16), igual que en B | `carga_estres_2026-11-29_fase_c.md` |
| CP-EST-04 | Recuperación | B y C | Pasa en parte: humo 16 de 16 en 29 s; memoria a +31 % sobre la línea base (criterio ±10 %) → D-057 (RT-17 ampliado) | `carga_estres_2026-11-29_fase_c.md` |

### 3.10 Compatibilidad (6)

| ID | Caso | Fase(s) | Resultado final | Evidencia |
|---|---|---|---|---|
| CP-COM-01 | Navegadores y resoluciones | B y C | Pasa: Chromium 159, Firefox 159 y WebKit 27.2 a 1280×720, 1366×768 y 1920×1080, sin errores de consola ni botones tapados | `reports/compatibilidad/compatibilidad_2026-11-29_fase_c.md` |
| CP-COM-02 | Microsoft Edge | C | Pasa tras corregir D-056: Edge 158.0.4370.45 en las 3 resoluciones | `compatibilidad_2026-11-29_fase_c.md` |
| CP-COM-03 | Servidor en Windows 11 | — | No ejecutado, justificado (RD-41) | `compatibilidad_2026-11-29_fase_c.md` |
| CP-COM-04 | Python y PostgreSQL | B y C | Pasa: PostgreSQL 16.16 con 405 de 405 en Python 3.12.14 y en 3.11.18; PostgreSQL 18.7 con 405 de 405 | `compatibilidad_2026-11-29_fase_c.md`, `reports/pruebas/versiones_2026-11-29_fase_c.txt` |
| CP-COM-05 | Variantes de NIfTI | A | Pasa (sin cambios desde la fase A) | Suite automatizada (`backend/tests/`) |
| CP-COM-06 | Modo demostración | B y C | Pasa: `arrancar_demo.sh` pasó el humo otra vez | `reports/pruebas/humo_2026-11-29_fase_c.md` |

## 4. Defectos de la fase C

| Id | Severidad | Tipo | Caso | Descripción | Estado |
|---|---|---|---|---|---|
| D-055 | Baja | 60 Chequeo (herramienta de prueba) | CP-SEG-06 | El generador `reports/seguridad/generar_zips_dicom_prueba.py` no crea rutas absolutas: `ZipFile.write` quita la `/` inicial. La API acepta ese .zip con razón, porque es seguro; con rutas absolutas reales responde 422 | Corregido (Juan): el generador arma los miembros con `ZipInfo` |
| D-056 | Baja | 50 Interfaz | CP-COM-02 | La aplicación no tenía ícono; Edge pide `/favicon.ico` y registra un 404 en la consola | Corregido (Sergio): `frontend/public/favicon.svg` y `<link rel="icon">` en `index.html` |
| D-057 | Baja | 90 Sistema | CP-EST-04 | Después de la carga de estrés uvicorn retiene unos 320 a 385 MB que no devuelve en reposo (+31 % a +37 % sobre la línea base); lejos del límite de 4 GB de CP-REN-05 | Abierto: aceptado en RT-17 (ampliado) por RD-41 |
| D-058 | Baja | 50 Interfaz | CP-USA-02 y 04 (HE-01, HE-02) | El botón «¿Necesitas ayuda?» tapaba contenido («Cargar estudio» a 1366×768 y texto del panel de la ROI) | Corregido (Sergio): el botón va en la franja del aviso fijo, a su derecha |
| D-059 | Baja | 50 Interfaz | CP-USA-03 (HE-03) | Con el estudio completado, el indicador seguía en «Procesar» y «Ver resultado» era un botón secundario | Corregido (Sergio): el indicador marca «Visualizar» y «Ver resultado» es el botón principal |
| D-060 | Baja | 10 Documentación/texto | CP-USA-02 (HE-05) | «Mis estudios» vacío decía «Solo archivos NIfTI», aunque la carga acepta DICOM en .zip | Corregido (Sergio): «Solo archivos de prueba (NIfTI o DICOM en .zip), sin datos personales.» |
| D-061 | Baja | 60 Chequeo (herramienta de prueba) | CP-REG-02 | Sin los NIfTI convertidos de PROMISE12, `scripts/verificar_fuga.py` informaba «0 casos compartidos» como si hubiera comparado | Corregido (Fernando): ahora escribe «No se comparó» con las cantidades |

D-056, D-058, D-059 y D-060 se verificaron con el recorrido en Edge, WebKit, Chromium y Firefox a 1280×720,
1366×768 y 1920×1080: 12 de 12 combinaciones OK. Queda de HE-01 que la imagen de la ROI empieza hacia y≈470 y
«Mostrar ROI» queda bajo el pliegue a 1366×768; se deja como recomendación de mejora, igual que los 13 hallazgos
cosméticos de la evaluación heurística.

## 5. Criterios de aceptación del plan

| N.º | Criterio | Umbral | Estado al 29/11 (fase C) |
|---|---|---|---|
| 1 | Casos ejecutados | 100 % de los 79 casos, o la no ejecución justificada y aprobada por el Director | Cumplido: 78 de 79; CP-COM-03 no ejecutado con justificación aprobada (RD-41) |
| 2 | Casos aprobados | 100 % de los casos Must y vitales; 90 % o más del total | Cumplido en lo que depende del equipo: 77 de 78 (98,7 %); CP-SEG-10 aceptado (RT-14); Must y vitales pasan. La aceptación formal de los CP-ACE es del Propietario |
| 3 | Suite automatizada | 100 % de las pruebas aprobadas en la versión bajo prueba | Cumplido: 405 de 405 (PostgreSQL 18.7 y 16.16; Python 3.12 y 3.11) |
| 4 | Defectos | 0 críticos y 0 altos abiertos; los medios y bajos abiertos, en el LOGD y como riesgo residual | Cumplido: abiertos D-047 a D-054 y D-057, aceptados en RT-14 a RT-18 |
| 5 | Criterios vitales del Acta | Flujo completo, aviso en las pantallas de resultados y ningún dato personal | Cumplido: flujo en 4 navegadores, aviso visible, P6 sin observaciones |
| 6 | Desempeño del modelo | Dice medio ≥ 0,80 en los 5 casos de prueba | Cumplido: 0,8925 (CP-REG-02 y CP-REG-03) |
| 7 | Rendimiento | Procesamiento ≤ 120 s; p95 de las rutas sin inferencia ≤ 1 s | Cumplido: fases A y B; en la carga de C, p95 ≤ 28 ms y trabajos de 18,2 s como máximo con 1 que procesa |
| 8 | Carga | Con 5 usuarios, 0 errores 5xx y trabajos en ≤ 120 s | Cumplido: CP-CAR-01 y 02 en B tras D-REN-01; CP-CAR-03 limpio en C |
| 9 | Seguridad | 0 alertas altas en ZAP; CP-SEG-01 a CP-SEG-07 aprobados | Cumplido; CP-SEG-10 aceptado (RT-14) |
| 10 | Usabilidad | ≥ 80 % de éxito sin ayuda por tarea, SUS medio ≥ 68 y 5 de 5 entienden el aviso | Cumplido con método alterno (RD-42): T1 a T5 sin ayuda (1 de 1), aviso entendido (1 de 1), heurística sin hallazgos bloqueantes; el SUS no se aplicó |
| 11 | Compatibilidad | Sin defectos bloqueantes en Chrome, Firefox y Edge a 1366 × 768 y 1920 × 1080 | Cumplido: Chromium, Firefox y Edge, y además WebKit |
| 12 | Trazabilidad | Cada caso enlazado a su requisito, con evidencia en el repositorio | Cumplido: matriz T9 con la evidencia de la fase C |

## 6. Riesgos residuales y decisiones

| Riesgo | Estado tras la fase C |
|---|---|
| RT-14 · Sin límite de intentos de acceso y enumeración de alias (D-047, D-052) | Sigue aceptado. CP-SEG-10 dio lo mismo que en B: 20 de 20 con 401, media 0,197 s, sin bloqueo ni retardo |
| RT-15 · Dependencias con avisos de DoS (D-048) | Sigue aceptado. Los mismos 158 avisos en 7 paquetes; 0 nuevos |
| RT-16 · Trabajo colgado si se cae la base (D-053) | Sigue aceptado. Se repitió en CP-EST-03: el trabajo 110 quedó `en proceso` sin fecha de fin |
| RT-17 · Memoria alta con subidas grandes (D-054) | Sigue aceptado y se amplía con D-057: uvicorn retiene unos 320 a 385 MB después del estrés. Lejos del límite de 4 GB |
| RT-18 · Cabeceras ausentes, `/docs` público y 404 en vez de 405 (D-049 a D-051) | Sigue aceptado. ZAP y la revisión con curl dieron lo mismo que en B |

| Decisión | Contenido |
|---|---|
| RD-40 | La fase C se adelanta al 29/11, después del cierre del ciclo 7, sobre `v0.7-ciclo7`. Sus correcciones y la versión 0.7.1 se etiquetan `v0.7.1` |
| RD-41 | CP-COM-03 no se ejecuta por no tener un equipo con Windows 11 (no ejecución justificada, criterio 1). D-057 se acepta como riesgo residual en RT-17 |
| RD-42 | RU-01 se cierra con el método alterno (prueba interna y evaluación heurística). Las sesiones con 5 estudiantes ajenos y el SUS quedan como mejora posterior, no como pendiente del proyecto |

## 7. Conclusión

La versión 0.7.1 cumple los 12 criterios del plan en lo que depende del equipo. La regresión pasa completa
(405 de 405), el flujo de CU01 a CU06 funciona en Chromium, Firefox, WebKit y Edge, el Dice medio es 0,8925, la carga
y el estrés no dejaron respuestas 5xx fuera de la caída provocada de la base, y la revisión no encontró datos
personales. La fase C no dejó defectos críticos, altos ni medios nuevos: de los 7 encontrados, 6 se corrigieron el
mismo día y 1 quedó aceptado en RT-17. Después de la fase C se corrigió D-062, también de severidad baja (sección 8).

Solo falta la firma y la decisión del Propietario del Proyecto, Ing. Jair Enrique Sanclemente Castro, en el acta
`reports/pruebas/aceptacion_2026-11-29.md`.

## 8. Después de la fase C (RD-43)

El 29/11, después de la fase C, se integró en la 0.7.1 lo que autoriza RD-43 (decide Yimis como Director): el rediseño
de la interfaz, el visor 3D con la ROI en el volumen (con el cambio de la malla en el backend, después del
congelamiento de RD-27) y D-062. Después se integraron el logo y los ajustes de animación, porque no cambian el flujo
ni los criterios. La condición de RD-43: compilación y recorrido en verde y pruebas del backend en verde (407).

| Cambio | Commits | Dónde queda |
|---|---|---|
| Rediseño de la interfaz igual a las pantallas originales, con animaciones (Sergio, PR #119) | `2dcdcf7`, `65d5b1a`, `4db4fa5` | Dentro de `v0.7.1` |
| Visor 3D que ubica la malla de la ROI dentro del volumen, con un corte axial navegable. `GET .../malla` devuelve también `"volumen": {"forma", "afin"}` (contrato de la API, sección 4.14); pruebas nuevas en `backend/tests/api/test_malla.py` (Sergio) | `616d75d` | Dentro de `v0.7.1` |
| D-062 (Yimis) | `aadd413` | Dentro de `v0.7.1` |
| Logo con el emblema en alta resolución y `favicon.ico` solo con el emblema; al entrar solo se mueven las barras; la barra de avance y las etapas quedan fijas al procesar y vuelve el control de opacidad de la ROI; en cola solo se mueve el relleno (Sergio, PR #123 a #125) | `9cb9b55`, `745c710`, `d2f27d1`, `1134571` | Después de `v0.7.1`; `desarrollo → main` con el PR #126 (`73e5b9c`) |

La versión de la aplicación sigue siendo 0.7.1; no hay v0.7.2. El backend no cambia después de `v0.7.1`.

**Defecto posterior a la fase C:**

| Id | Severidad | Tipo | Caso | Descripción | Estado |
|---|---|---|---|---|---|
| D-062 | Baja | 50 Interfaz | CP-COM-01 (WebKit) | Con el acceso fuera del marco, el indicador de la API pedía `/api/salud` al entrar y WebKit registraba un error de consola al cancelarse la petición | Corregido (Yimis, `aadd413`): la consulta espera 600 ms y se cancela al salir |

Con D-062 el proyecto suma 62 defectos (D-001 a D-062). D-062 no cambia el conteo de los 79 casos ni sus resultados de
la sección 3.

**Verificación final sobre `73e5b9c`:**

| Verificación | Resultado |
|---|---|
| Compilación de la interfaz (`npm run build`) | Limpia |
| Recorrido de 16 pasos con el modelo real a 1366×768 | 16 de 16 pasos en Chromium 159, Firefox 159 y WebKit 27.2, sin errores de consola (WebKit ya sin el de D-062); Edge no se repitió porque el ejecutable usado en la fase C ya no estaba en el equipo. Pruebas: 407 de 407 (366 del backend con PostgreSQL 18 y el modelo real, y 41 de `tests/`) |

Con las pruebas nuevas de `test_malla.py`, la suite del backend pasa de 405 a 407 pruebas.

## 9. Esfuerzo

Horas de la fase C según el LOGT (bloque «Fase C»): plan 8 h, real 9,25 h (+16 %); valor ganado 8 h (100 %).

| Persona | Plan h | Real h | Desviación | Real por tarea |
|---|---:|---:|---:|---|
| Yimis | 1 | 1 | 0 % | C1 0,5; informe 0,5 |
| Juan | 0,75 | 1,5 | +100 % | C2 1; informe 0,5 |
| Sergio | 1,5 | 1,75 | +17 % | C4 1,25; correcciones 0,5 |
| Yeison | 2,75 | 1,75 | -36 % | C3 0,75; C4 0,75; correcciones 0,25 |
| Fernando | 2 | 3,25 | +63 % | C2 0,25; C3 1,75; correcciones 0,25; informe 1 |
| **Equipo** | **8** | **9,25** | **+16 %** | |

Lo de RD-43 se registra en la tarea 1827 del ciclo 7, sin plan (0 h plan), el 29/11:

| Bloque | Quién | Real h |
|---|---|---:|
| Rediseño de la interfaz según las pantallas originales, con animaciones | Sergio | 3 |
| Visor 3D con la ROI dentro del volumen (malla con «volumen», contrato y pruebas) | Sergio 1 · Yeison 0,5 | 1,5 |
| Logo, favicon y ajustes de las animaciones y de la opacidad | Sergio | 1 |
| D-062 (consulta de salud en WebKit) | Yimis | 0,25 |
| Revisión e integración de los PR #119 a #126 y verificación (compilación y recorrido) | Yimis 0,5 · Fernando 0,5 | 1 |
| Corrección de la documentación (L19, RD-43, T10, informes) | Fernando 0,75 · Juan 0,75 · Yimis 0,5 · Yeison 0,25 | 2,25 |
| **Total 1827** | | **9** |

Por persona en la 1827: Sergio 5 h; Yimis 1,25 h; Fernando 1,25 h; Juan 0,75 h; Yeison 0,75 h. Al no tener plan, no
cambia el valor ganado (ciclo 7: 53 h de 64, 82,8 %).

*Uso académico y experimental. Los resultados de Prosta-AI no son un diagnóstico, no sustituyen la valoración de un
profesional de la salud y la aplicación no es un dispositivo médico.*
