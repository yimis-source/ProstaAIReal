# Prosta-AI

Aplicación web académica y experimental para la segmentación 3D de la próstata en resonancia magnética
(MRI) y la visualización de la región de interés (ROI). Proyecto del curso Gestión de Proyectos de TI,
Ingeniería de Sistemas, Universidad Santiago de Cali, periodo 2026-2.

> **Uso académico y experimental. Los resultados no son un diagnóstico, no sustituyen la evaluación de un
> profesional de la salud y la aplicación no es un dispositivo médico.**

## Alcance

- Solo conjuntos de datos públicos y anónimos, con procedencia y licencia documentadas (Ley 1581 de 2012,
  Decreto 1377 de 2013).
- Modelo de segmentación 3D (U-Net de MONAI con PyTorch), evaluado con Dice e IoU.
- Aplicación web: React (Vite), FastAPI, PostgreSQL y almacenamiento de archivos en disco.
- Gestión con PMBOK 6 (plantillas Open PM / PM²); desarrollo con **TSP en 7 ciclos**; requisitos según
  ISO/IEC/IEEE 29148. Detalle en el [Acta de Constitución](<docs/docsf/1.1 Inicio/1.1.1 Acta de inicio - Prosta-AI (corregida).docx>)
  (v1.1 corregida; la [v1.0 en PDF](<docs/docsf/1.1 Inicio/1.1.1 Acta de inicio - Prosta-AI.pdf>)) y en la
  [metodología TSP](docs/gestion/metodologia_tsp.md).

## Estado

Los ciclos 1 a 6 están cerrados. El ciclo 7 es el de cierre académico (documentación final, lecciones
aprendidas y acta de aceptación). El 24/11 el Propietario del Proyecto adelantó la entrega final al 28/11 y los
ciclos 6 y 7 se replanificaron con recorte de alcance; el 27/11 el equipo adelantó también el cierre del ciclo 7
a ese día.

| Hito / ciclo | Contenido | Estado |
|---|---|---|
| H001 | Acta, metodología TSP | Cerrado (05/10) |
| H002 | SRS, casos de uso, matriz de trazabilidad | Cerrado (12/10) |
| Ciclo 1 | Adquisición y comprensión de datos | Cerrado (25/10, `v0.1-ciclo1`) |
| Ciclo 2 | Control de calidad, formato NIfTI, división por paciente, preprocesamiento y diseño | Cerrado (30/10, `v0.2-ciclo2`) |
| Ciclo 3 | Segmentación 3D con el modelo preentrenado, inferencia y evaluación preliminar | Cerrado (10/11, `v0.3-ciclo3`; replanificado desde el 13/11) |
| Ciclo 4 | Generación de la región de interés (ROI) e imagen con aviso no clínico | Cerrado (12/11, `v0.4-ciclo4`; replanificado desde el 20/11) |
| Ciclo 5 | Evaluación técnica del modelo: métricas, análisis de errores, ajuste fino y límites | Cerrado (23/11, `v0.5-ciclo5`) |
| Ciclo 6 | Aplicación web integrada (Entregables 6 y 7) | Cerrado (27/11, `v0.6-ciclo6`; replanificado desde el 02/12) |
| Ciclo 7 | Cierre académico (Entregable 8) | En cierre (27/11; la etiqueta `v0.7-ciclo7` va en el merge de cierre a `main`; replanificado desde el 09/12) |

## Qué hace la aplicación

| Caso de uso | Qué hace | Estado |
|---|---|---|
| CU01 · Acceso | Alias y contraseña; el primer acceso pide confirmar la contraseña y solo se guardan el alias y su hash. Sin registro de cuentas ni roles | Implementado |
| CU02 · Cargar estudio | Carga de NIfTI (`.nii`, `.nii.gz`) con máscara de referencia opcional; valida formato y tamaño (50 MB por archivo, 150 MB por estudio), rechaza archivos dañados y vacía los campos de texto de la cabecera antes de guardar (RF-05) | Implementado, solo NIfTI |
| CU03 · Procesar | Botón «Procesar»; el trabajo corre en segundo plano por las cinco etapas (control de calidad, preparación, segmentación, ROI y evaluación) y la pantalla de estado muestra cada una y los errores | Implementado |
| CU04 · Ver la ROI | Visor por cortes con la máscara superpuesta, interruptor «Mostrar ROI», panel «¿Qué estoy viendo?» con Dice e IoU (si hay referencia) y límites, y el aviso de uso no diagnóstico | Implementado |
| CU05 · Mis estudios | Historial de los estudios del usuario con su estado y su Dice | Implementado (entró en el punto de decisión del 26/11) |

Quedó fuera de la versión entregada, por la replanificación del 24/11:

- **CU06**, asistente con agentes de IA (RF-20 a RF-22, prioridad Could).
- **Visor 3D** (no es requisito de la SRS; el visor entregado es por cortes 2D).
- **Carga de DICOM** en `.zip` (parte de RF-02 y RF-03): estaba condicionada y no entró.
- **RU-01** (usabilidad con usuarios de prueba) no se realizó; queda como riesgo residual.

Detalle en el [análisis de impacto del recorte](docs/gestion/replanificacion/impacto_ciclo6.md), el
[informe al Propietario del Proyecto](docs/gestion/replanificacion/informe_docente_ciclo6.md) y la sección
«Alcance excluido y no realizado» de la [trazabilidad T7](docs/gestion/trazabilidad.md).

## Resultados

- **Modelo:** `prostate_mri_anatomy` v0.3.6 del MONAI Model Zoo (U-Net 3D, Apache 2.0), entrenado por sus autores
  con Prostate158; por eso Prostate158 no sirve para evaluarlo. El ajuste fino con Task05 (tarea 1603) dio
  Dice 0,8735 y no se adoptó. Ver [modelo y licencias](docs-tecnicos/modelo-y-licencias.md).
- **Métricas** en los 5 casos de prueba de MSD Task05 ([informe del ciclo 5](reports/evaluacion/informe_metricas_ciclo5.md)):
  **Dice 0,8925 ± 0,0340**, IoU 0,8071 ± 0,0534 (meta RF-24: ≥ 0,80). Son 5 casos: las cifras no se pueden
  generalizar.
- **RR-01 por la API** ([informe del 27/11](reports/rendimiento/rr01_api_2026-11-27.md)): los 5 casos de prueba
  enviados por la API web en CPU (AMD Ryzen 5 5600G, sin GPU). Procesamiento: media 15,2 s y máximo 17,5 s; de
  punta a punta, con la carga: media 20,8 s y máximo 24,0 s, frente a 120 s. **Se cumple.**
- **RA-01** ([informe del 27/11](reports/reproducibilidad/ra01_2026-11-27.md)): desde un clon limpio, 241 pruebas
  en verde y `prostate_34` con Dice 0,910 por la API; **se cumple con observaciones** (transitivas sin fijar, proxy
  de Vite fijo en el puerto 8000).
- Antes, sin la API: 13–16 s por estudio en CPU con memoria pico ≈ 2 GB
  ([tarea 1408](reports/rendimiento/rendimiento_1408_2026-11-07.md)); en GPU (Colab, Tesla T4) unos 5 s por estudio
  ([tarea 1602](reports/rendimiento/rendimiento_1408_gpu_2026-11-13.md)). Las cifras de CPU y GPU no son comparables.
- **ROI:** la máscara vuelve a la rejilla de la imagen original (vecino más cercano); en los 5 casos de prueba la
  forma y la afín coinciden con la imagen ([`reports/roi/`](reports/roi/verificacion_roi_2026-11-11.md)). La imagen
  exportada lleva impreso el aviso de uso académico y no diagnóstico.

## Instalar y arrancar

Resumen; la guía completa está en [`documentacion-tecnica/instalacion.md`](documentacion-tecnica/instalacion.md)
y el uso en [`documentacion-tecnica/uso.md`](documentacion-tecnica/uso.md). Requiere Python 3.12, Node.js 20 o
superior y PostgreSQL (`initdb`, `pg_ctl`) en el `PATH`.

```bash
# Desde la raíz del repositorio
cd backend && uv sync --extra dev && uv pip install -e . --no-deps && cd ..   # entorno de Python (PyTorch de CPU) y paquete prosta_ai
backend/.venv/bin/python scripts/descargar_datos.py    # MSD Task05_Prostate (CC BY-SA 4.0) en datos/
backend/.venv/bin/python scripts/descargar_modelo.py   # modelos/prostate_mri_anatomy (Apache 2.0)
scripts/postgres_local.sh iniciar                      # clúster local en .pgdata/, puerto 5433
(cd backend && .venv/bin/alembic upgrade head)         # tablas de la base
backend/.venv/bin/python -m pytest -q                  # pruebas

# Terminal 1: API en http://localhost:8000
cd backend && .venv/bin/uvicorn prosta_ai.api.app:create_app --factory --port 8000

# Terminal 2: interfaz en http://localhost:5173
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

Prostate158 y PROMISE12 se descargan a mano (ver `docs/datos/procedimiento_descarga.md`).

## Estructura

```
backend/               API FastAPI (prosta_ai/api), persistencia (models, repositories, migrations), almacenamiento,
                       procesamiento en segundo plano (processing) y pipeline de segmentación y ROI (pipeline)
frontend/              Interfaz en React con Vite: acceso, carga, estado, ROI con visor y panel, historial
entrenamiento/         División por paciente, evaluación (evaluar.py) y ajuste fino (entrenar.py, cuaderno de Colab)
scripts/               Descarga, inventario, anonimización, control de calidad, conversión, fuga, ROI, rendimiento
                       y PostgreSQL local
tests/                 Pruebas de los scripts (las del backend están en backend/tests/)
reports/               datos/, calidad/, division/, evaluacion/, rendimiento/, reproducibilidad/ (RA-01) y roi/: resultados
                       de los scripts y de las pruebas
docs/gestion/          Metodología TSP, trazabilidad, registros TSP (tsp/), replanificación y cierre
docs/ejecucion/        Requisitos, arquitectura, módulos, modelo de datos y contrato de la API
docs/datos/            Criterios, fichas de licencia, revisiones en 3D Slicer, informe de datos, protocolo de evaluación
docs/diseno/           Visor y texto explicativo de la ROI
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
| 7 | [ciclo7_lanzamiento.md](docs/gestion/tsp/ciclo7_lanzamiento.md) (replanificación del 27/11: cierre el 27/11, 30 h) | Al cerrar el ciclo |

- Registros: [LOGT, tiempos](docs/gestion/tsp/LOGT_registro_tiempos.md) y [LOGD, defectos](docs/gestion/tsp/LOGD_registro_defectos.md).
- [Trazabilidad T7](docs/gestion/trazabilidad.md), foto final al cierre del ciclo 7: los 39 requisitos de la SRS con su
  evidencia; de los 29 Must, 27 completos y 2 sin la parte de DICOM; RA-01 cumplido con observaciones y RU-01 no
  realizada.
- Replanificación de los ciclos 6 y 7: [análisis de impacto](docs/gestion/replanificacion/impacto_ciclo6.md) e
  [informe al Propietario del Proyecto](docs/gestion/replanificacion/informe_docente_ciclo6.md).
- Cierre: [riesgos residuales](docs/gestion/cierre/riesgos_residuales.md) y
  [registro de decisiones](docs/gestion/cierre/registro_decisiones.md). El acta de aceptación, el Informe de Fin de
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
