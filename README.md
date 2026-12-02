# Prosta-AI

Aplicación web académica y experimental para la segmentación 3D de la próstata en resonancia magnética
(MRI) y la visualización de la región de interés (ROI). Proyecto del curso Gestión de Proyectos de TI,
Ingeniería de Sistemas, Universidad Santiago de Cali, periodo 2026-2.

**Demostración en línea:** <https://prosta-ai.kindsmoke-07c196e5.canadacentral.azurecontainerapps.io>
(versión 0.7.1 en Azure Container Apps; la primera visita puede tardar de 30 a 60 s mientras arranca).

> **Uso académico y experimental. Los resultados no son un diagnóstico, no sustituyen la evaluación de un
> profesional de la salud y la aplicación no es un dispositivo médico.**

## Alcance

- Solo conjuntos de datos públicos y anónimos, con procedencia y licencia documentadas (Ley 1581 de 2012,
  Decreto 1377 de 2013).
- Modelo de segmentación 3D (U-Net de MONAI con PyTorch), evaluado con Dice e IoU.
- Aplicación web: React (Vite), FastAPI, PostgreSQL y almacenamiento de archivos en disco.
- Demostración académica en un contenedor; fuera de alcance la producción con alta disponibilidad, soporte y
  mantenimiento (Acta 3.1.2).
- Gestión con PMBOK 6 (plantillas Open PM / PM²); desarrollo con **TSP en 7 ciclos**; requisitos según
  ISO/IEC/IEEE 29148. Detalle en el [Acta de Constitución](<docs/docsf/1.1 Inicio/1.1.1 Acta de inicio - Prosta-AI (corregida).docx>)
  (v1.1 corregida; la [v1.0 en PDF](<docs/docsf/1.1 Inicio/1.1.1 Acta de inicio - Prosta-AI.pdf>)) y en la
  [metodología TSP](docs/gestion/metodologia_tsp.md).

## Estado

Los siete ciclos están cerrados. La versión final es la **0.7.1** (etiqueta `v0.7.1`). El ciclo 7 se cerró con
la 0.7.0 (etiqueta `v0.7-ciclo7`, en el merge de cierre `desarrollo → main`). El 24/11 el Propietario del Proyecto
adelantó la entrega final al 28/11 y los ciclos 6 y 7 se replanificaron con recorte de alcance. La noche del 28/11
el equipo amplió el ciclo 7 (RD-36): volvieron DICOM, el asistente CU06 y el visor 3D, se preparó una demostración
en un contenedor y se ejecutó la fase B del Plan de Pruebas v1.0 sobre la versión final. El 29/11, después del
cierre, se ejecutó la fase C del Plan de Pruebas sobre `v0.7-ciclo7` (RD-40). La 0.7.1 trae sus correcciones y,
por RD-43, el rediseño de la interfaz igual a las pantallas originales (barra lateral, comparador de la ROI con dos
visores sincronizados, animaciones), el visor 3D que ubica la ROI dentro del volumen con un corte axial y la
corrección de D-062. Después de la etiqueta, sin cambiar la versión, entraron el logo con el emblema y ajustes de
las animaciones.

| Hito / ciclo | Contenido | Estado |
|---|---|---|
| H001 | Acta, metodología TSP | Cerrado (05/10) |
| H002 | SRS, casos de uso, matriz de trazabilidad | Cerrado (12/10) |
| Ciclo 1 | Adquisición y comprensión de datos | Cerrado (25/10, `v0.1-ciclo1`) |
| Ciclo 2 | Control de calidad, formato NIfTI, división por paciente, preprocesamiento y diseño | Cerrado (30/10, `v0.2-ciclo2`) |
| Ciclo 3 | Segmentación 3D con el modelo preentrenado, inferencia y evaluación preliminar | Cerrado (10/11, `v0.3-ciclo3`; replanificado desde el 13/11) |
| Ciclo 4 | Generación de la región de interés (ROI) e imagen con aviso no clínico | Cerrado (12/11, `v0.4-ciclo4`; replanificado desde el 20/11) |
| Ciclo 5 | Evaluación técnica del modelo: métricas, análisis de errores, ajuste fino y límites | Cerrado (23/11, `v0.5-ciclo5`; replanificado desde el 25/11) |
| Ciclo 6 | Aplicación web integrada (Entregables 6 y 7) | Cerrado (27/11, `v0.6-ciclo6`; replanificado desde el 02/12) |
| Ciclo 7 | Cierre académico (Entregable 8), ampliado con DICOM, CU06, visor 3D, demostración y fase B de pruebas; después del cierre, fase C y 0.7.1 | Cerrado (29/11, `v0.7-ciclo7` y `v0.7.1`; replanificado desde el 09/12) |

## Qué hace la aplicación

| Caso de uso | Qué hace |
|---|---|
| CU00 · Inicio | Accesos rápidos, los últimos estudios del usuario y la entrada al asistente |
| CU01 · Acceso | Alias y contraseña; el primer acceso pide confirmar la contraseña y solo se guardan el alias y su hash. Sin registro de cuentas ni roles |
| CU02 · Cargar estudio | NIfTI (`.nii`, `.nii.gz`) o una serie DICOM axial en `.zip`, con máscara de referencia NIfTI opcional. Valida formato y tamaño (50 MB por archivo, 150 MB por estudio) y rechaza archivos dañados. El DICOM se convierte a NIfTI sin ningún metadato y del NIfTI se vacían los campos de texto de la cabecera (RF-05) |
| CU03 · Procesar | Botón «Procesar»; el trabajo corre en segundo plano por las cinco etapas (control de calidad, preparación, segmentación, ROI y evaluación) y la pantalla de estado muestra cada una y los errores |
| CU04 · Ver la ROI | Comparador por cortes con dos visores sincronizados («Original» y «Original + ROI», mismo corte y zoom), interruptor «ROI» y opacidad; vista 3D que ubica la superficie de la ROI dentro del volumen con un corte axial navegable; panel «¿Qué estoy viendo?» con Dice e IoU (si hay referencia) y límites, y **descarga del resultado** en `.zip` (máscara de la ROI, imagen con el aviso y resumen) |
| CU05 · Mis estudios | Historial con el estado y el Dice de cada estudio; **eliminar** un estudio con sus archivos y resultados |
| CU06 · Asistente | Orientación sobre el uso de la aplicación en un panel en todas las pantallas y en la pantalla «Asistente». Motor por reglas con base de conocimiento fija; responde con los datos del trabajo abierto, rechaza con un texto fijo toda pregunta de salud y no cambia nada. Proveedor LLM local (Ollama) opcional, apagado por defecto |

El detalle de cada requisito, con su evidencia y su prueba, está en la [trazabilidad T10](docs/gestion/trazabilidad.md):
los 29 Must y los 3 Could implementados; de los 7 Should, 5 implementados, RA-01 cumplido y RU-01 cumplido con un
método alterno (RD-42).

## Resultados

- **Modelo:** `prostate_mri_anatomy` v0.3.6 del MONAI Model Zoo (U-Net 3D, Apache 2.0), entrenado por sus autores
  con Prostate158; por eso Prostate158 no sirve para evaluarlo. El ajuste fino con Task05 (tarea 1603) dio
  Dice 0,8735 y no se adoptó. Ver [modelo y licencias](docs-tecnicos/modelo-y-licencias.md).
- **Métricas** en los 5 casos de prueba de MSD Task05 ([informe del ciclo 5](reports/evaluacion/informe_metricas_ciclo5.md)):
  **Dice 0,8925 ± 0,0340**, IoU 0,8071 ± 0,0534 (meta RF-24: ≥ 0,80). Las regresiones de las fases B y C dan lo mismo. Son 5
  casos: las cifras no se pueden generalizar.
- **RR-01 por la API** ([informe del 27/11](reports/rendimiento/rr01_api_2026-11-27.md)): los 5 casos de prueba
  por la API web en CPU (AMD Ryzen 5 5600G, sin GPU), con un máximo de 24,0 s de punta a punta frente a 120 s.
  **Se cumple**, también con 5 usuarios a la vez (fase B).
- **ROI:** la máscara vuelve a la rejilla de la imagen original (vecino más cercano); en los 5 casos de prueba la
  forma y la afín coinciden con la imagen ([`reports/roi/`](reports/roi/verificacion_roi_2026-11-11.md)).
- **RA-01:** la reproducibilidad desde un clon limpio ([informe del 27/11](reports/reproducibilidad/ra01_2026-11-27.md))
  se cumplía con dos observaciones, el entorno sin bloquear y el proxy de Vite fijo en el puerto 8000. Las dos
  están corregidas: `backend/uv.lock` versionado, `[build-system]` en `backend/pyproject.toml` y `VITE_API_URL`.
  En la fase B el entorno se armó desde cero con `uv sync --extra dev --locked` y `npm ci`.

### Fase B de pruebas (29/11)

Sobre la versión 0.7.0, con PostgreSQL y el modelo real, en un solo equipo con CPU (Arch Linux).

| Tipo | Resultado | Informe |
|---|---|---|
| Humo y regresión | Pasan: 405 pruebas sin fallos; recorrido de CU01 a CU06 en el navegador, 16 de 16 pasos en 26 s; Dice sin cambios | [humo](reports/pruebas/humo_2026-11-29.md), [regresión](reports/pruebas/regresion_2026-11-29.md) |
| Rendimiento complementario | Pasa: p95 de las consultas ≤ 26,3 ms y pico de memoria de 1,51 GB | [rendimiento](reports/rendimiento/rendimiento_complementario_2026-11-29.md) |
| Carga (Locust) | Pasa tras corregir D-REN-01: p95 de la consulta de estado 23 ms; el trabajo más lento tarda 68,4 s con 5 usuarios; 0 errores 5xx | [carga](reports/rendimiento/carga_2026-11-29.md) |
| Estrés | Pasa: el límite de 120 s se pasa entre 10 y 15 usuarios que procesan sin pausa; 0 errores 5xx y 73 de 73 trabajos completados. Con PostgreSQL caído el trabajo en curso queda colgado (D-EST-01, riesgo residual) | [estrés](reports/rendimiento/estres_2026-11-29.md) |
| Compatibilidad | Chromium y Firefox pasan en 1280×720, 1366×768 y 1920×1080; WebKit no se pudo lanzar en Linux; Python 3.11 y 3.12 dan lo mismo; Edge y Windows quedaron para la fase C | [compatibilidad](reports/compatibilidad/compatibilidad_2026-11-29.md) |
| Seguridad | Sin hallazgos críticos ni altos; OWASP ZAP base, pip-audit y npm audit ejecutados; aislamiento entre usuarios y zip slip, bien. Quedan como riesgos residuales los intentos de acceso sin límite, las cabeceras de seguridad y la actualización de starlette y python-multipart (RT-14 y siguientes) | [seguridad](reports/seguridad/seguridad_2026-11-29.md) |
| Usabilidad (RU-01) | Preparada: guion, cuestionario SUS y plantilla. Se cerró en la fase C con método alterno | [usabilidad](reports/usabilidad/usabilidad_2026-11-29.md) |

### Fase C de pruebas (29/11, después del cierre)

Sobre `v0.7-ciclo7` (RD-40), en el mismo equipo. Resumen en
[`reports/pruebas/informe_fase_c_2026-11-29.md`](reports/pruebas/informe_fase_c_2026-11-29.md). Se ejecutaron
78 de los 79 casos del plan; 77 se aprueban (98,7 %).

| Tipo | Resultado | Informe |
|---|---|---|
| Humo y regresión | Pasan: entorno desde cero, 405 de 405 con PostgreSQL 18.7, recorrido de 16 de 16 pasos; `verificar_roi.py` da 5 de 5 casos y Dice medio 0,8925 | [humo](reports/pruebas/humo_2026-11-29_fase_c.md), [regresión](reports/pruebas/regresion_2026-11-29_fase_c.md), [ROI](reports/roi/verificacion_roi_2026-11-29.md) |
| Seguridad (repetida) | Igual que en la fase B: sin alertas altas; 0 datos personales en la base, el almacenamiento, el registro y el `.zip` exportado; los intentos de acceso siguen sin límite (RT-14) | [seguridad](reports/seguridad/seguridad_2026-11-29_fase_c.md) |
| Carga y estrés (repetidos) | Pasan: con 1 usuario que procesa y 10 que navegan, 0 errores 5xx y p95 del historial 28 ms; el límite de 120 s se pasa entre 10 y 15 usuarios, igual que en la fase B. Tras el estrés la API retiene memoria (D-057, riesgo residual RT-17) | [carga y estrés](reports/rendimiento/carga_estres_2026-11-29_fase_c.md) |
| Compatibilidad | Pasa en 4 navegadores (Edge, WebKit, Chromium y Firefox) a 1280×720, 1366×768 y 1920×1080, 12 de 12; 405 de 405 con PostgreSQL 16 y 18 y con Python 3.11 y 3.12. Windows 11 con WSL2 no se ejecutó, por no tener un equipo con Windows 11 (RD-41) | [compatibilidad](reports/compatibilidad/compatibilidad_2026-11-29_fase_c.md), [PostgreSQL 16](reports/compatibilidad/postgresql16_2026-11-29.md) |
| Usabilidad (RU-01) | Cumplida con método alterno (RD-42): prueba interna con un integrante (T1 a T5 sin ayuda, 0 errores, aviso identificado; sin SUS) y evaluación heurística sin hallazgos bloqueantes | [usabilidad](reports/usabilidad/usabilidad_2026-11-29.md), [heurística](reports/usabilidad/evaluacion_heuristica_2026-11-29.md) |
| Aceptación | El equipo ensayó los 9 casos con prostate_34: resultado en 45 s y Dice 0,9105. Falta la firma del Propietario | `reports/pruebas/aceptacion_2026-11-29.md` |

Defectos nuevos: D-055 a D-061, todos de severidad baja. Seis se corrigieron en la 0.7.1 y D-057 se aceptó como
riesgo residual (RD-41).

### Después de la fase C (29/11, RD-43)

Sobre `desarrollo` en `73e5b9c`, con el rediseño, el visor 3D en el volumen (la malla de la API devuelve también
`"volumen": {"forma", "afin"}`, contrato 4.14) y D-062 (la consulta de salud registraba un error de consola en
WebKit; severidad baja, corregido en la 0.7.1): `npm run build` limpio, 407 pruebas del backend (394 pasan y 13 se
omiten sin PostgreSQL ni el modelo real) y recorrido de 16 pasos con el modelo real a 1366×768:
16 de 16 pasos en Chromium 159, Firefox 159 y WebKit 27.2, sin errores de consola (WebKit ya sin el de D-062); Edge no se repitió porque el ejecutable usado en la fase C ya no estaba en el equipo. Pruebas: 407 de 407 (366 del backend con PostgreSQL 18 y el modelo real, y 41 de `tests/`). El LOGD queda con 62 defectos.

## Demostración

La aplicación se puede levantar en un solo contenedor (`Dockerfile` en la raíz): la API sirve la interfaz
compilada, usa SQLite y el asistente por reglas, y no arranca sin una `PROSTA_SECRET_KEY` propia. La guía
[`docs/despliegue/demo_huggingface.md`](docs/despliegue/demo_huggingface.md) explica cómo publicarla en un Space de
Hugging Face y cómo probarla en local sin Docker. La demostración quedó publicada en Azure Container Apps
(Azure for Students), en <https://prosta-ai.kindsmoke-07c196e5.canadacentral.azurecontainerapps.io>, porque Hugging Face ya pide la suscripción PRO para los Spaces con Docker. Es una demostración académica: los datos se pierden al reiniciar y solo deben usarse
casos públicos de prueba.

## Instalar y arrancar

Resumen; la guía completa está en [`documentacion-tecnica/instalacion.md`](documentacion-tecnica/instalacion.md)
y el uso en [`documentacion-tecnica/uso.md`](documentacion-tecnica/uso.md). Requiere Python 3.12 con
[uv](https://docs.astral.sh/uv/), Node.js 20 o superior y PostgreSQL (`initdb`, `pg_ctl`) en el `PATH`.

```bash
# Desde la raíz del repositorio
(cd backend && uv sync --extra dev)                    # versiones exactas de uv.lock (PyTorch de CPU) y paquete prosta_ai
backend/.venv/bin/python scripts/descargar_datos.py    # MSD Task05_Prostate (CC BY-SA 4.0) en datos/
backend/.venv/bin/python scripts/descargar_modelo.py   # modelos/prostate_mri_anatomy (Apache 2.0)
scripts/postgres_local.sh iniciar                      # clúster local en .pgdata/, puerto 5433
(cd backend && .venv/bin/alembic upgrade head)         # tablas de la base
backend/.venv/bin/python -m pytest -q                  # pruebas

# Terminal 1: API en http://localhost:8000
cd backend && .venv/bin/uvicorn prosta_ai.api.app:create_app --factory --port 8000

# Terminal 2: interfaz en http://localhost:5173 (otra dirección de la API: VITE_API_URL)
cd frontend && npm ci && npm run dev
```

La configuración se lee de variables `PROSTA_*` o de `backend/.env` (copiar `backend/.env.example`). La
configuración por defecto es solo para desarrollo: fuera de él hay que cambiar `PROSTA_SECRET_KEY`.

Scripts del pipeline y de las evidencias (desde la raíz, con `backend/.venv/bin/python`):

```bash
python scripts/inventario_datos.py              # reports/datos/inventario_datos.md y .csv
python scripts/verificar_anonimizacion.py       # reports/datos/verificacion_anonimizacion.md
python scripts/control_calidad.py               # reports/calidad/control_calidad.md (RF-10)
python scripts/convertir_nifti.py               # datos/convertidos/ (NIfTI 3D)
python scripts/verificar_fuga.py                # reports/division/verificacion_division.md (RC-04)
python -m entrenamiento.evaluar --modelo prostate_mri_anatomy   # reports/evaluacion/
python scripts/generar_roi.py --caso prostate_13   # salidas/: imagen, máscara y PNG con aviso
python scripts/medir_rr01_api.py --url http://localhost:8000 ...   # reports/rendimiento/ (RR-01 por la API)
```

Prostate158 y PROMISE12 se descargan a mano (ver `docs/datos/procedimiento_descarga.md`). Las pruebas de carga
(`tests/carga/`) y el recorrido en el navegador (`tests/e2e/`) tienen su propio README.

## Pendientes

Lo que queda a cargo del equipo después de la fase C:

- **Aceptación:** la firma del Propietario del Proyecto en `reports/pruebas/aceptacion_2026-11-29.md`. La parte del equipo
  en la tarea 1820 está terminada (acta preparada y 9 casos ensayados) y el desarrollo está al 100 % (LOGT L20).

Windows 11 con WSL2 (CP-COM-03) no se ejecutó, por no tener un equipo con Windows 11 (RD-41). Las sesiones de
usabilidad con 5 estudiantes ajenos y el SUS quedan como mejora posterior (RD-42).
- **Riesgos residuales** de las fases B y C: límite de intentos de acceso, cabeceras de seguridad, `/docs` público en la
  demostración, actualización de starlette y python-multipart, trabajo colgado si se cae PostgreSQL y memoria con
  muchas subidas grandes a la vez o retenida tras el estrés. Las limitaciones vigentes están en
  [`documentacion-tecnica/limitaciones.md`](documentacion-tecnica/limitaciones.md).

## Estructura

```
backend/               API FastAPI (prosta_ai/api), persistencia (models, repositories, migrations), almacenamiento,
                       procesamiento en segundo plano (processing), pipeline de segmentación, ROI, DICOM y malla 3D
                       (pipeline) y asistente de orientación (assistant)
frontend/              Interfaz en React con Vite, con la barra lateral de las pantallas originales: inicio, acceso,
                       carga, procesamiento, ROI con comparador 2D, visor 3D en el volumen y panel, historial y asistente
entrenamiento/         División por paciente, evaluación (evaluar.py) y ajuste fino (entrenar.py, cuaderno de Colab)
scripts/               Descarga, inventario, anonimización, control de calidad, conversión, fuga, ROI, rendimiento,
                       PostgreSQL local y arranque de la demostración (arrancar_demo.sh)
tests/                 Pruebas de los scripts, carga con Locust (carga/) y recorrido en el navegador con Playwright
                       (e2e/); las del backend están en backend/tests/
reports/               datos/, calidad/, division/, evaluacion/, rendimiento/, reproducibilidad/ (RA-01), roi/ y los
                       informes de las fases B y C: pruebas/, compatibilidad/, seguridad/ y usabilidad/
Dockerfile             Contenedor de la demostración (interfaz compilada, API y SQLite)
docs/gestion/          Metodología TSP, trazabilidad, registros TSP (tsp/), replanificación y cierre
docs/ejecucion/        Requisitos, arquitectura, módulos, modelo de datos y contrato de la API
docs/datos/            Criterios, fichas de licencia, revisiones en 3D Slicer, informe de datos, protocolo de evaluación
docs/diseno/           Visor y texto explicativo de la ROI
docs/despliegue/       Guía de la demostración en Hugging Face Spaces
docs/docsf/            Documentos originales entregados (PM², Open PM, TSP), por grupo de procesos
docs-tecnicos/         Modelo preentrenado y licencias
documentacion-tecnica/ Documentación técnica (instalación, arquitectura, código, flujo, uso, decisiones, límites)
gitbook/               Libro de gestión publicado con GitBook (sincronizado desde main; ver gitbook-docs.yaml)
```

## Equipo

| Integrante | Rol de desarrollo | Grupo de procesos | Rol TSP |
|---|---|---|---|
| Yimis Buenaventura | Director de Proyecto / Líder | Trazabilidad | Líder del equipo |
| Juan David Riascos Erazo | Analista | Monitoreo y control | Gerente de calidad y proceso |
| Sergio Gabriel Meneses Silva | Diseñador | Cierre | Gerente de soporte |
| Yeison Bolaños Ruiz | Desarrollador | Inicio | Gerente de desarrollo |
| Fernando José Angulo Núñez | Tester | Planeación | Gerente de planeación |

Propietario del Proyecto: Ing. Jair Enrique Sanclemente Castro (docente).

## Gestión

TSP adaptado en 7 ciclos ([metodología](docs/gestion/metodologia_tsp.md)); cada ciclo tiene lanzamiento y
postmortem en [`docs/gestion/tsp/`](docs/gestion/tsp/).

| Ciclo | Lanzamiento | Postmortem |
|---|---|---|
| 1 | [ciclo1_lanzamiento.md](docs/gestion/tsp/ciclo1_lanzamiento.md) | [ciclo1_postmortem.md](docs/gestion/tsp/ciclo1_postmortem.md) |
| 2 | [ciclo2_lanzamiento.md](docs/gestion/tsp/ciclo2_lanzamiento.md) | [ciclo2_postmortem.md](docs/gestion/tsp/ciclo2_postmortem.md) |
| 3 | [ciclo3_lanzamiento.md](docs/gestion/tsp/ciclo3_lanzamiento.md) | [ciclo3_postmortem.md](docs/gestion/tsp/ciclo3_postmortem.md) |
| 4 | [ciclo4_lanzamiento.md](docs/gestion/tsp/ciclo4_lanzamiento.md) | [ciclo4_postmortem.md](docs/gestion/tsp/ciclo4_postmortem.md) |
| 5 | [ciclo5_lanzamiento.md](docs/gestion/tsp/ciclo5_lanzamiento.md) | [ciclo5_postmortem.md](docs/gestion/tsp/ciclo5_postmortem.md) |
| 6 | [ciclo6_lanzamiento.md](docs/gestion/tsp/ciclo6_lanzamiento.md) (replanificación del 24/11) | [ciclo6_postmortem.md](docs/gestion/tsp/ciclo6_postmortem.md): 88 h reales frente a 81 h plan (+9 %), valor ganado 100 %, 21 defectos |
| 7 | [ciclo7_lanzamiento.md](docs/gestion/tsp/ciclo7_lanzamiento.md) (replanificación del 27/11; ampliación del 28/11, RD-36; fase C, RD-40: 64 h de plan) | [ciclo7_postmortem.md](docs/gestion/tsp/ciclo7_postmortem.md): 76,75 h reales con la tarea 1827 (L19), valor ganado 100 % (64 de 64 h, L20); cerrado el 29/11 con `v0.7-ciclo7`, y `v0.7.1` el mismo día |

- Registros: [LOGT, tiempos](docs/gestion/tsp/LOGT_registro_tiempos.md) (versión L20) y [LOGD, defectos](docs/gestion/tsp/LOGD_registro_defectos.md) (D7.4, 62 defectos).
  Valor ganado del proyecto: **100 %** (451 de 451 h de plan, L20; en L19, 97,6 %): el desarrollo está terminado y los entregables de cierre (1803 a 1805) entregados; real 511,75 h en total, con la 1820 y las tareas sin plan.
- [Trazabilidad T10](docs/gestion/trazabilidad.md), con la fase C y lo integrado después (RD-43): los 39 requisitos de la SRS con su evidencia y
  cada caso de las fases B y C con su requisito y su informe; 37 implementados, RA-01 cumplido y RU-01 cumplido con
  método alterno (RD-42).
- Replanificación de los ciclos 6 y 7: [análisis de impacto](docs/gestion/replanificacion/impacto_ciclo6.md) e
  [informe al Propietario del Proyecto](docs/gestion/replanificacion/informe_docente_ciclo6.md).
- Cierre: [riesgos residuales](docs/gestion/cierre/riesgos_residuales.md) y
  [registro de decisiones](docs/gestion/cierre/registro_decisiones.md) (43 decisiones; la ampliación es RD-36; la fase C, RD-40 a RD-42; lo integrado en la 0.7.1 después de la fase C, RD-43). El acta de aceptación, el Informe de Fin de
  Proyecto y las lecciones aprendidas son entregables del curso que se preparan fuera del repositorio.
- Contrato de la API: [`docs/ejecucion/contrato_api.md`](docs/ejecucion/contrato_api.md).

## Ramas y versiones

- `main`: versión entregada; solo recibe merges desde `desarrollo` al cerrar un hito o un ciclo.
- `desarrollo`: integración. Todo cambio entra por pull request revisado.
- Una rama por integrante: `lider/yimis-buenaventura`, `analista/juan-riascos`, `disenador/sergio-meneses`,
  `desarrollador/yeison-bolanos`, `tester/fernando-angulo`. Antes de trabajar, cada rama se sincroniza con
  `desarrollo`.
- Al cerrar cada ciclo: pull request `desarrollo → main` y etiqueta `v0.N-cicloN`.
- Mensajes de commit: `tipo(ámbito): descripción` con `feat`, `fix`, `docs`, `test` o `chore`.

## Datos

| Conjunto | Uso en Prosta-AI | Licencia |
|---|---|---|
| Medical Segmentation Decathlon, Task05_Prostate (32 casos con máscara) | Conjunto principal | CC BY-SA 4.0 |
| Prostate158 (139 casos de entrenamiento) | Respaldo, solo de referencia | Sin licencia indicada en Zenodo; el reto exige acuerdo de uso no comercial y sin redistribución |
| PROMISE12 (50 + 30 casos) | Solo referencia: 12 casos de MSD son el mismo estudio (ver `reports/division/`) | Condiciones del reto (registro) |

Detalle en `docs/datos/`. División por paciente de MSD Task05: 22 entrenamiento / 5 validación / 5 prueba
(semilla 2026, `entrenamiento/division_task05.json`). Ningún dato médico se sube al repositorio: `datos/`, imágenes (`*.nii*`, `*.mhd`,
`*.raw`, `*.dcm`), archivos comprimidos, pesos de modelos y el almacenamiento de la aplicación están en `.gitignore`.

## Licencias y citas

Las licencias del modelo, de los datos y de las dependencias, y lo que exige cada una, están en
[`docs-tecnicos/modelo-y-licencias.md`](docs-tecnicos/modelo-y-licencias.md). Resumen: pesos de
`prostate_mri_anatomy` bajo Apache 2.0 (Copyright (c) Keno Bressem), entrenados con Prostate158, cuyo acuerdo
limita el uso a investigación no comercial; MSD Task05 bajo CC BY-SA 4.0 (atribución y compartir igual).

Cita del conjunto principal: Antonelli, M. et al. The Medical Segmentation Decathlon. *Nat Commun* 13, 4128
(2022). https://doi.org/10.1038/s41467-022-30695-9. La cita del modelo y de Prostate158 está en el mismo documento.
