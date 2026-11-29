# Revisión de calidad de la documentación final · Prosta-AI

**Autor:** Juan David Riascos Erazo (Analista, Monitoreo y control; Gerente de calidad y proceso) · **Fecha:** 27/11/2026 · **Versión:** 1.0 · **Tarea:** 1806 (revisión final, 0,5 h) y control de calidad del cierre del ciclo 7 · Proyecto Prosta-AI, Universidad Santiago de Cali 2026-2

Revisión de la documentación del cierre sobre la versión que se va a integrar. Como Gerente de calidad no corrijo archivos de otros integrantes: cada hallazgo queda **abierto** con su responsable y la corrección propuesta. Los hallazgos en mis archivos (`docs/gestion/cierre/`, LOGD y `docs/gestion/replanificacion/`) quedan **cerrados** en el mismo commit de esta revisión. La actualización de `riesgos_residuales.md` va aparte (tarea 1801).

## 1. Alcance

Versión revisada: la combinación, sin conflictos, de `origin/desarrollo` (con CU04 de Sergio, PR #104) y las ramas locales del 27/11 que todavía no tienen PR:

| Rama | Último commit | Qué trae |
|---|---|---|
| `desarrollador/yeison-bolanos` | `952a116` | Toda `documentacion-tecnica/`, `frontend/README.md` y `backend/tests/integracion/README.md` (1802) |
| `lider/yimis-buenaventura` | `3b3ea66` | `README.md`, `gitbook/`, `docs-tecnicos/modelo-y-licencias.md` (1806); `.gitignore` con `backend/uv.lock`, y `uv pip install -e . --no-deps` en `docs/entorno_desarrollo.md` y `entrenamiento/README.md` |
| `tester/fernando-angulo` | `cfdeced` | RR-01 por la API, postmortem del ciclo 6, replanificación del ciclo 7, LOGT L14 y RA-01 (`reports/reproducibilidad/ra01_2026-11-27.md`) |

Documentos revisados (88 archivos Markdown): `README.md`; `documentacion-tecnica/*`; `gitbook/*`; `docs-tecnicos/*`; `frontend/README.md`; `backend/tests/integracion/README.md`; `docs/entorno_desarrollo.md`; `entrenamiento/README.md`; `docs/gestion/` (metodología, trazabilidad T6, `tsp/` con lanzamientos, postmortems, LOGT y LOGD, `replanificacion/` y `cierre/`), y `reports/` (todos, con atención a `rendimiento/` y `reproducibilidad/`). Para contrastar se leyeron también `.gitignore`, `backend/pyproject.toml`, `backend/migrations/versions/`, `backend/prosta_ai/pipeline/io.py`, `frontend/vite.config.js` y `frontend/src/`.

Las líneas citadas son las de la versión combinada. Las de mis archivos son las de antes de corregirlos.

## 2. Método

1. **Worktree temporal** con la combinación de las cuatro ramas (merges en un HEAD separado, sin rama nueva), borrado al terminar.
2. **Script de enlaces y rutas:** recorre cada enlace Markdown relativo y cada ruta entre backticks con `/` y comprueba que exista desde la carpeta del documento, desde la raíz, `backend/`, `frontend/` o `backend/prosta_ai/`. Dio 128 avisos; a mano se descartaron los que no son errores: carpetas que no se versionan (`datos/`, `modelos/`, `salidas/`, `almacenamiento/`, `.pgdata/`, `backend/.venv`, `backend/.env`, `dist/`), rutas de la API y de la interfaz (`/acceso`, `/cargar`, `/estudios`), nombres de ramas y rutas relativas a `frontend/src/`. Ningún enlace Markdown está roto; queda una ruta mal escrita (RC-20).
3. **Búsquedas de texto** sobre los 88 archivos: términos que las reglas de redacción del equipo excluyen (vocabulario de otras metodologías ágiles y palabras que presenten resultados como no reales), correos del equipo, «Ejecutar», CU06, lenguaje clínico (diagnóstico, clínico, tumor, lesión, patología) fuera del aviso, horas exactas (`hh:00`, `hh:30`), «todavía», «pendiente», «no existe», `uv.lock`, `uv sync`, `--no-deps`, migraciones `0001`/`0002`, versiones de paquete y etiquetas.
4. **Cifras clave**, documento por documento, contra su fuente:

| Cifra | Fuente | Resultado |
|---|---|---|
| Dice 0,8925 ± 0,0340 e IoU 0,8071 ± 0,0534 (5 casos de prueba) | `reports/evaluacion/informe_metricas_ciclo5.md` | Coincide en README, documentación técnica, GitBook, `docs-tecnicos/` y gestión |
| Ajuste fino: Dice 0,8735 (± 0,0317), no adoptado | `reports/evaluacion/evaluacion_prostate_task05_ft_2026-11-21.md` | Coincide en todos; en `entrenamiento/README.md` el estado está desactualizado (RC-07) |
| RR-01 por la API: procesamiento media 15,2 s y máx. 17,5 s; de punta a punta media 20,8 s y máx. 24,0 s | `reports/rendimiento/rr01_api_2026-11-27.md` | Coincide en README, `uso.md`, `limitaciones.md`, `documentacion-tecnica/README.md`, `modelo-y-licencias.md`, GitBook y postmortem del ciclo 6 |
| RA-01: se cumple con observaciones (D-1 a D-10) | `reports/reproducibilidad/ra01_2026-11-27.md` | 241 pruebas con PostgreSQL y 229 + 12 omitidas sin él, igual que el postmortem. El README y el GitBook no dan el resultado (RC-06) |
| Ciclo 6: 81 h plan, 88 h reales, +9 %, valor ganado 100 % | `ciclo6_postmortem.md`, LOGT L14 | Coincide en README, GitBook y postmortem; las sumas por fecha (26 + 21,5 + 22 + 18,5) y por persona dan 88 h |
| Defectos: 32 acumulados, 21 del ciclo 6 | LOGD D6.3 | Coincide; resumen por ciclo, por fase y por tipo recalculado desde las filas. Con D-033 (esta revisión) el acumulado pasa a 33 y el ciclo 7 a 2; el ciclo 6 sigue en 21 |
| Paquete 0.6.0 | `backend/pyproject.toml`, `backend/prosta_ai/__init__.py` | Coincide en `documentacion-tecnica/README.md` y RR-01 |
| Alembic `0002` (head) | `backend/migrations/versions/` | Coincide en `instalacion.md`, `arquitectura.md`, `decisiones.md`, `introduccion.md`, `backend/tests/integracion/README.md` y postmortem |
| Cierre del ciclo 7 el 27/11 (H009: 09/12 → 28/11 → 27/11); entrega el 28/11 | `ciclo7_lanzamiento.md`, «Replanificación (27/11)» | Coincide en README, metodología, LOGT, GitBook (hitos, cronograma, ciclos); dentro del propio lanzamiento quedan secciones con el plan anterior (RC-17) |

## 3. Hallazgos

Gravedad: **Alta**, impide instalar, usar o entender la entrega; **Media**, contradicción entre documentos o instrucción incompleta que hace fallar un paso; **Baja**, desactualización o falta de precisión que no cambia el resultado.

### 3.1 Abiertos

| ID | Archivo:línea | Qué | Gravedad | Responsable | Estado |
|---|---|---|---|---|---|
| RC-01 | `documentacion-tecnica/instalacion.md:33-34` | Dice que `.gitignore` no excluye `backend/uv.lock` y que aparece en `git status` sin seguimiento. Con la rama de Yimis, `.gitignore:41` ya lo ignora (`git check-ignore` lo confirma). Las dos ramas se escribieron en paralelo y, al integrarlas, el texto contradice el repositorio. **Corrección:** «`uv sync` crea un `backend/uv.lock` local; `.gitignore` lo excluye, así que no aparece en `git status` ni se versiona». | Media | Yeison | Abierto |
| RC-02 | `frontend/README.md:43` | «CU05 Mis estudios: historial con estado, Dice e IoU». La pantalla (`frontend/src/pages/MisEstudios.jsx:73-84`) muestra solo el Dice; la API devuelve los dos. **Corrección:** «historial con estado y Dice», como `README.md:48`. | Baja | Yeison | Abierto |
| RC-03 | `README.md:87` | El resumen de instalación hace `uv sync --extra dev` sin `uv pip install -e . --no-deps`, que sí está en `instalacion.md:43`, `docs/entorno_desarrollo.md:33` y `entrenamiento/README.md:23`. Sin ese paso, `python -m entrenamiento.evaluar` (`README.md:112`) no encuentra `prosta_ai` (`instalacion.md:48-51`). **Corrección:** `cd backend && uv sync --extra dev && uv pip install -e . --no-deps && cd ..`. | Media | Yimis | Abierto |
| RC-04 | `README.md:98` | `npm install`, mientras `frontend/README.md:14` e `instalacion.md:150` usan `npm ci` para instalar las versiones de `package-lock.json` (RA-01, D-7). **Corrección:** `npm ci`. | Baja | Yimis | Abierto |
| RC-05 | `README.md:129`; `gitbook/carpeta-docs.md:17` | La lista de `reports/` no incluye `reproducibilidad/`, donde está la evidencia de RA-01. **Corrección:** agregar `reproducibilidad/` (RA-01). | Baja | Yimis | Abierto |
| RC-06 | `README.md:61-77`; `gitbook/README.md:35`; `gitbook/1.3-ejecucion/evaluacion-y-rendimiento.md` | Dan RR-01 pero no el resultado de RA-01 (se cumple con observaciones, `reports/reproducibilidad/ra01_2026-11-27.md`), que es la otra evidencia de calidad del cierre. **Corrección:** una viñeta: «RA-01: desde un clon limpio, 241 pruebas en verde y `prostate_34` con Dice 0,910 por la API; se cumple con observaciones (transitivas sin fijar, proxy de Vite fijo en el puerto 8000)». | Baja | Yimis | Abierto |
| RC-07 | `entrenamiento/README.md:6-8` | «Estado (ciclo 3): […] El ajuste fino de esta carpeta queda preparado pero no ejecutado». Se ejecutó en el ciclo 5 (tarea 1603, Dice 0,8735) y no se adoptó; así lo dicen `limitaciones.md:16-18`, `introduccion.md:25` y `modelo-y-licencias.md:11`. **Corrección:** «Estado (ciclo 5): el ajuste fino se ejecutó en Colab (1603) con Dice 0,8735 en los 5 casos de prueba, por debajo del preentrenado (0,8925), y no se adoptó». | Media | Yimis | Abierto |
| RC-08 | `docs/entorno_desarrollo.md:5-6` | «ejecuten el pipeline con las mismas versiones (RA-01). Las versiones quedan fijadas en `backend/pyproject.toml`». Solo están fijadas las directas; las transitivas se resuelven al instalar (RA-01, D-2; `instalacion.md:31-32`; `limitaciones.md:36-38`). **Corrección:** «Las dependencias directas quedan fijadas en `backend/pyproject.toml`; las transitivas no (ver `documentacion-tecnica/limitaciones.md`)». | Baja | Yimis | Abierto |
| RC-09 | `docs/entorno_desarrollo.md:59-60` | La solución de `numpy.core.multiarray` es «`uv sync` de nuevo», que desinstala `prosta_ai` (`instalacion.md:51`), y la de `ModuleNotFoundError: prosta_ai` no menciona `uv pip install -e . --no-deps`. **Corrección:** en las dos filas, «`uv sync --extra dev` y después `uv pip install -e . --no-deps`». | Baja | Yimis | Abierto |
| RC-10 | `gitbook/1.5-cierre/riesgos-residuales.md:10, 18, 20` | Describe la versión 1.0 (26/11) y dice que la 1.1 está pendiente. Con el commit de la 1801 de esta noche, `riesgos_residuales.md` pasa a la versión 1.1 con la cuenta final. **Corrección:** ficha «Versión 1.1 del 27/11/2026» y la cuenta de la sección 7 de ese documento. | Media | Yimis | Abierto |
| RC-11 | `gitbook/1.5-cierre/registro-de-decisiones.md:10, 16, 19-20` | «33 decisiones» y «Pendiente: la decisión de dejar DICOM fuera…». El registro pasa a la versión 1.1 con 35 (RD-34, DICOM fuera; RD-35, cierre del ciclo 7 el 27/11 y RU-01 como riesgo residual). **Corrección:** versión 1.1 del 27/11, 35 decisiones (16 de los ciclos 6 y 7) y quitar «Pendiente». | Media | Yimis | Abierto |
| RC-12 | `gitbook/1.4-monitoreo-y-control/ciclos-tsp.md:10, 22` | «LOGD versión D6.3» y «defectos D-001 a D-032». Con esta revisión el LOGD es D6.4 con D-033 (ciclo 7). **Corrección:** D6.4 y D-001 a D-033; el ciclo 6 sigue con 21. | Baja | Yimis | Abierto |
| RC-13 | `README.md:37`; `documentacion-tecnica/README.md:26`; `gitbook/1.4-monitoreo-y-control/ciclos-tsp.md:19`; `gitbook/1.4-monitoreo-y-control/trazabilidad-t6.md:10`; `docs/gestion/tsp/ciclo6_postmortem.md` | Citan la etiqueta `v0.6-ciclo6` como hecha, pero no existe ni en local ni en `origin` (la última es `v0.5-ciclo5`). **Corrección:** crear `v0.6-ciclo6` sobre el commit congelado y `v0.7-ciclo7` en el merge `desarrollo` → `main` del cierre (1808), antes de entregar. | Media | Yimis | Abierto |
| RC-14 | `gitbook/1.3-ejecucion/casos-de-uso.md:21, 24`; `gitbook/1.3-ejecucion/diseno-de-interfaz.md:3, 18` | Transcriben el diagrama UML y el diseño: CU06 y la pantalla «asistente IA» aparecen sin decir que quedaron fuera de la versión entregada, y CU03 se llama «Ejecutar el procesamiento automático» sin aclarar que en la interfaz el botón dice «Procesar» (D-006). **Corrección:** una nota en cada página: «CU06 y su pantalla quedaron fuera de la versión entregada (replanificación del 24/11); en la interfaz, CU03 se inicia con el botón “Procesar”». | Baja | Yimis | Abierto |
| RC-15 | `docs/gestion/trazabilidad.md:66, 83` | RA-01 «Se verifica en el ciclo 7». Ya hay resultado: se cumple con observaciones. La T6 es la foto al congelar; la T7 (1808) debe pasarlo a cumplido con observaciones y RU-01 a no realizado. | Baja | Yimis | Abierto (para la T7) |
| RC-16 | `docs/gestion/tsp/ciclo6_lanzamiento.md:66`; `docs/gestion/tsp/LOGT_registro_tiempos.md:297` | Hora exacta en textos del ciclo 6: «(26/11, 12:00)» y «el punto de decisión de las 12:00». **Corrección:** «al mediodía del 26/11», como en `ciclo6_postmortem.md:17, 92, 157` y en el GitBook. | Baja | Fernando | Abierto |
| RC-17 | `docs/gestion/tsp/ciclo7_lanzamiento.md:47, 49, 52, 56-58, 183, 189` | Las secciones 1 y 6 conservan el plan del 25/11: H009 el 28/11, RA-01 y RU-01 «con 3 estudiantes» el 28/11 y la revisión de la documentación el 28/11. La línea 7 dice que vale la replanificación y que solo se actualizaron las secciones 3, 5 y 7, pero el mismo documento da dos fechas de cierre. **Corrección:** actualizar esas líneas al 27/11, o marcar cada una con «(plan del 25/11; ver “Replanificación (27/11)”)». | Baja | Fernando | Abierto |
| RC-18 | `reports/reproducibilidad/ra01_2026-11-27.md:84-92, 116` | Las desviaciones D-1 a D-10 citan líneas de la documentación de antes de la 1802 y la 1806, y el informe no dice cuáles ya se corrigieron: D-1 (README), D-3 (`0002`), D-4 (puerto), D-5 (`.venv/bin/uvicorn`), D-6 (pruebas y variables `PROSTA_TEST_*`), D-7 (`npm ci`) y D-10 (introducción y README) están corregidas; D-2 y D-8 quedan como limitaciones (`limitaciones.md:34-38`); D-9 es del procedimiento. Tampoco anota que `uv sync` no instala `prosta_ai`, que se corrigió en la 1806. **Corrección:** una sección final «Estado de las desviaciones tras la 1802 y la 1806», sin cambiar lo medido. | Baja | Fernando | Abierto |

### 3.2 Del código congelado (no se corrige)

| ID | Archivo:línea | Qué | Gravedad | Responsable | Estado |
|---|---|---|---|---|---|
| RC-19 | `backend/prosta_ai/pipeline/io.py:7-8, 60` | El docstring dice que la lectura de DICOM «llega con la carga de estudios de la aplicación (ciclo 6)» y el error dice «La lectura de DICOM se habilita en el ciclo 6 (carga de estudios).». DICOM quedó fuera (RD-34). La API ya rechaza el `.zip` antes de llegar aquí, así que el mensaje no se ve en la web, pero sí al llamar a `load_volume(..., "DICOM")`. El código está congelado (RD-27) y no es un defecto que impida la demostración. **Corrección futura:** «La lectura de DICOM no está disponible en esta versión». | Baja | Yeison | Aceptado: riesgo residual RT-04 (`riesgos_residuales.md`, v1.1) |

### 3.3 Cerrados en esta revisión (archivos míos)

| ID | Archivo:línea | Qué | Gravedad | Responsable | Estado |
|---|---|---|---|---|---|
| RC-20 | `docs/gestion/cierre/registro_decisiones.md:25` | La evidencia de RD-06 citaba `fuentes/1.3.2.4b_justificacion_arquitectura_software.md`, que no existe desde la raíz; el archivo está en `docs/ejecucion/fuentes/`. Registrado como **D-033** en el LOGD (C7, 1801, tipo 10, DIS → REV). | Baja | Juan | Cerrado: ruta completa |
| RC-21 | `docs/gestion/cierre/registro_decisiones.md:53, 57`; `docs/gestion/replanificacion/impacto_ciclo6.md:97, 190, 228, 239`; `docs/gestion/replanificacion/informe_docente_ciclo6.md:38, 53`; `docs/gestion/tsp/LOGD_registro_defectos.md:63` | Horas exactas («12:00», «18:00») en textos de los ciclos 6 y 7. | Baja | Juan | Cerrado: «al mediodía» y «al final de la tarde» |
| RC-22 | `docs/gestion/cierre/registro_decisiones.md:56, 67` | RD-32 (ciclo 7 en dos partes, el 28/11) quedó superada el 27/11 y la decisión sobre DICOM figuraba como pendiente. | Media | Juan | Cerrado: versión 1.1 con RD-34 (DICOM fuera) y RD-35 (cierre del ciclo 7 el 27/11, RU-01 como riesgo residual); 35 decisiones |
| RC-23 | `docs/gestion/tsp/LOGD_registro_defectos.md:89` | El resumen decía «C7 (al 26/11)». | Baja | Juan | Cerrado: «C7 (al 27/11)», con D-033 (versión D6.4) |
| RC-24 | `docs/gestion/cierre/riesgos_residuales.md` (todo) | Versión 1.0 con 11 filas marcadas «se revisa al congelar el código» y RT-08 con RU-01 y RA-01 el 28/11. | Media | Juan | Se cierra con la versión 1.1 (commit de la 1801, a continuación de este) |

### 3.4 Comprobaciones sin hallazgos

- No aparecen los términos excluidos por las reglas de redacción del equipo ni correos del equipo.
- «Ejecutar» no está en `frontend/src/`; en los documentos solo aparece al describir D-006, ya cerrado, y en el nombre UML de CU03 (RC-14).
- CU06 no figura como hecho en ningún documento: en README, documentación técnica, trazabilidad, postmortem y GitBook figura como fuera de la versión entregada. El único matiz es el GitBook de diseño (RC-14).
- No hay lenguaje clínico fuera del aviso. Las menciones a «diagnóstico» y «clínico» son el aviso o exclusiones del alcance.
- Ningún enlace Markdown relativo está roto en los 88 archivos.
- Las desviaciones de RA-01 que pedían un cambio en la documentación técnica están corregidas en la 1802 (ver RC-18).

## 4. Resumen

| Estado | Yeison | Yimis | Fernando | Juan | Total |
|---|---:|---:|---:|---:|---:|
| Abierto | 2 | 13 | 3 | 0 | 18 |
| Aceptado (código congelado) | 1 | 0 | 0 | 0 | 1 |
| Cerrado | 0 | 0 | 0 | 5 | 5 |
| **Total** | **3** | **13** | **3** | **5** | **24** |

Por gravedad, de los 18 abiertos ninguno es alto, 6 son medios (RC-01, RC-03, RC-07, RC-10, RC-11 y RC-13) y 12 son bajos.

## 5. Conclusión

La documentación final es coherente en lo que importa para la entrega: las cifras del modelo (Dice 0,8925 ± 0,0340; ajuste fino 0,8735, no adoptado), RR-01 por la API (15,2 s y 17,5 s de procesamiento; 20,8 s y 24,0 s de punta a punta), las horas del ciclo 6 (81 h plan, 88 h reales, +9 %, valor ganado 100 %), los 21 defectos del ciclo 6, la versión 0.6.0 y la revisión `0002` de Alembic coinciden en todos los documentos y con su fuente. No hay enlaces rotos, ni lenguaje clínico fuera del aviso, ni CU06 presentado como hecho.

Ningún hallazgo es alto. Los seis medios hay que corregirlos antes de entregar: RC-01 (contradicción sobre `backend/uv.lock`), RC-03 (paso de instalación que falta en el README), RC-07 (estado del ajuste fino), RC-10 y RC-11 (GitBook del cierre desactualizado frente a las versiones 1.1) y RC-13 (etiqueta `v0.6-ciclo6` que no existe). Los doce bajos pueden quedar para la siguiente versión sin que cambie lo que se entrega. Las correcciones son de texto, no tocan el código congelado y caben en el margen del 28/11. El mensaje de DICOM en `io.py` (RC-19) queda como riesgo residual.

*Uso académico y experimental. Los resultados de Prosta-AI no son un diagnóstico, no sustituyen la valoración de un profesional de la salud y la aplicación no es un dispositivo médico.*
