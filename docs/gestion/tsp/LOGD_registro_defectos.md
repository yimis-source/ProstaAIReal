# Registro de defectos (LOGD) · Prosta-AI

**Versión:** D7.4 · **Fecha:** 29/11/2026 · **Autor:** Juan David Riascos Erazo (Gerente de calidad y proceso) · TSP adaptado (ver `docs/gestion/metodologia_tsp.md`)

Se agrega D-008 (ciclo 4). El 23/11/2026 se agregan al resumen los defectos del ciclo 5 (D-009 y D-010). El 13/11/2026 (PR #50) se corrigió D-006 en el diseño; quedó abierto hasta implementarlo en la interfaz del ciclo 6.

El 24/11/2026 se agregan los defectos del ciclo 6 (D-011 a D-019) y la fase COMP (compilación del frontend). El 25/11/2026 se agregan D-020 a D-022. El 26/11/2026 se agregan D-023 a D-029 (D-024 es del ciclo 7). El 27/11/2026 se agregan D-030 a D-032, se cierra D-006 (verificado en la 1714) y se cierra el resumen del ciclo 6. En la noche del 27/11/2026 se agrega D-033 (ciclo 7), encontrado en la revisión de calidad de la documentación final (1806, `docs/gestion/cierre/revision_calidad_documentacion.md`).

El 29/11/2026 se agregan D-034 a D-054, todos del ciclo 7: D-034 a D-040 son de la ampliación de la noche del 28/11 y la madrugada del 29/11 (RD-36, tareas 1822 a 1826), y D-041 a D-054 son de la fase B del Plan de Pruebas v1.0, decididos por Yimis en la 1818. Se agrega la fase PS. Quedan abiertos 8 defectos (D-047 a D-054) que Yimis aceptó en la 1818 como riesgos residuales (RT-14 a RT-18 de `docs/gestion/cierre/riesgos_residuales.md`, v1.3). La columna «Descripción» da entre paréntesis el ID que cada defecto tiene en su informe de la fase B.

También el 29/11/2026, después del cierre del ciclo 7, se agregan D-055 a D-061, de la fase C del Plan de Pruebas v1.2 (RD-40): repetición sobre la versión final, CP-REG-02, Edge, WebKit, PostgreSQL 16 y la evaluación heurística de RU-01. Se corrigen 6 el mismo día (con la versión 0.7.1) y D-057 queda abierto, aceptado por Yimis como riesgo residual en RT-17 (RD-41). En la columna «Tarea», C2, C3 y C4 son las tareas de la fase C del plan.

En la versión D7.4 (29/11/2026) D-062 pasa de la tarea 1818 a la 1827 (trabajo sin plan después del LOGT L18, RD-43) y su columna de commit queda en `aadd413`; además, el texto del rendimiento de revisión del ciclo 7 se corrige a 6 % (2 de 31), como en la tabla. Siguen 62 defectos.

## Leyenda

**Tipos de defecto (TSP):**

| Tipo | Nombre |
|---:|---|
| 10 | Documentación |
| 20 | Sintaxis |
| 30 | Construcción / paquetes |
| 40 | Asignación |
| 50 | Interfaz |
| 60 | Chequeo |
| 70 | Datos |
| 80 | Función |
| 90 | Sistema |
| 100 | Entorno |

**Fases (donde se inyecta o se remueve el defecto):**

| Fase | Significado |
|---|---|
| REQ | Requisitos |
| DIS | Diseño |
| IMP | Implementación (código) |
| REV | Revisión (por PR o entre pares) |
| EJE | Ejecución / uso |
| PU | Prueba unitaria |
| INT | Integración |
| COMP | Compilación / construcción (`npm run build`) |
| PS | Prueba del sistema (fases B y C del Plan de Pruebas: humo, regresión, compatibilidad, rendimiento, carga, estrés, seguridad y evaluación heurística sobre la versión integrada) |

El tiempo de corrección es el tiempo que costó arreglarlo (horas), sin contar el de encontrarlo. «—» solo significa que sigue abierto (en ese caso la fase removido también es «—» y el commit dice el riesgo residual que lo cubre); «— (dentro de …)», que se corrigió dentro de las horas de otra tarea.

## Registro

| ID | Fecha | Ciclo | Tarea | Tipo | Fase inyectado | Fase removido | Tiempo de corrección | Descripción | Encontró | Corrigió | Commit / PR |
|---|---|---|---|---:|---|---|---:|---|---|---|---|
| D-001 | 11/10 | H002 | H04 | 10 | REQ | REV | 0,3 h | En `01_requisitos.md` RF-04 quedó sin caso de uso (CU02) y sin origen en la matriz (4.1). | Yimis (revisión del PR #3) | Juan | PR #3 |
| D-002 | 19/10 | C1 | 1204 | 80 | IMP | REV | 0,3 h | `inventario_datos.py` contaba «con máscara» la unión de `imagesTr` y `labelsTr` (contaría imágenes sin etiqueta); debe ser la intersección. | Juan (revisión del PR) | Yeison | PR #7 |
| D-003 | 23/10 | C1 | 1203 | 10 | DIS | REV | 0,2 h | La ficha de PROMISE12 dejaba «por verificar» si la carpeta de prueba trae máscaras; el inventario muestra 30 máscaras. | Fernando | Juan | PR #10 |
| D-004 | 29/10 | C2 | 1301 | 60 | IMP | PU | 1,5 h | Un `.nii.gz` truncado pasaba el control de calidad: SimpleITK lo abre sin error y rellena con ceros los cortes faltantes. Ahora se comprueba el flujo gzip completo antes de leer. | Fernando (prueba `test_archivo_truncado_se_excluye`) | Yeison | PR #19 |
| D-005 | 29/10 | C2 | 1304 | 80 | IMP | PU | 0,2 h | `verificar_fuga.py` comparaba el Dice de las máscaras con `== 1.0` (flotante) y no marcaba prostate_16 ≡ Case23 como misma máscara. | Fernando | Fernando (con Juan) | PR #19 |
| D-006 | 28/10 | C2 | 1307 | 50 | DIS | REV | — (dentro del PR #50 y de la 1710) | La pantalla CU03 y el diagrama de navegación dicen «Ejecutar»; debe ser «Procesar». El diseño se corrigió el 13/11/2026 (pantalla CU03, diagrama de navegación e introducción; PR #50) y la implementación con la pantalla de estado (1710). Verificado en la 1714 el 27/11/2026: la interfaz dice «Procesar» y «Procesar de nuevo» (`frontend/src/pages/Estado.jsx`) y el indicador de pasos dice «Procesar» (`frontend/src/components/Pasos.jsx`); no aparece «Ejecutar» en ninguna pantalla. | Juan (revisión del PR #17) | Sergio | PR #50 y `3cde9d0` |
| D-007 | 05/11 | C3 | 1407 | 80 | IMP | PU | 2,5 h | Sin `.eval()` el dropout (0,15) y la normalización por lotes seguían en modo entrenamiento: prostate_13 Dice 0,2065 (61 289 vóxeles) y prostate_28 0,1726; con `.eval()` 0,9012 (22 172 vóxeles) y 0,8320. Prueba de regresión `assert not modelo.training`. | Fernando (depuración en pareja) | Yeison | PR #29 |
| D-008 | 10/11 | C4 | 1503 | 50 | IMP | PU | 0,5 h | Al agregar la etapa ROI, `PipelineInput` exige `output_dir` y `entrenamiento/evaluar.py` dejó de funcionar; ahora escribe las salidas en una carpeta temporal. | Yeison (al correr la evaluación) | Yeison | PR #41 |
| D-009 | 19/11 | C5 | 1604 | 80 | IMP | PU | 0,2 h | `hd95()` y `distancia_media_superficie()` devuelven `nan` en vez de `inf` cuando solo una máscara está vacía (`np.percentile`/`np.mean` de `[inf]`); la prueba `test_metricas_superficie_mascaras_vacias` falla. Origen: tarea 1604. No afecta los 5 casos reales (ninguna máscara vacía). | Juan (prueba `test_metricas_superficie_mascaras_vacias`) | Juan | `fix(evaluacion): HD95 y distancia media devuelven inf con una máscara vacía (1604)` |
| D-010 | 13/11 | C5 | 1602 | 80 | IMP | EJE | — (dentro de las horas de 1602) | `scripts/medir_rendimiento.py` (tarea 1408) escribía siempre «## GPU: No disponible en este equipo», aunque se midiera con `--dispositivo cuda`, y no medía la memoria de la GPU. Se vio al medir en Colab (Tesla T4). Ahora la sección depende del dispositivo, pone el nombre de la GPU y su memoria pico, y el informe se llama `rendimiento_1408_gpu_<fecha>.md`. Prueba: `tests/test_medir_rendimiento.py`. | Yimis (medición en Colab) | Fernando | `feat(rendimiento): informe y memoria de la GPU en la medición, y resultados en Colab (1602)` |
| D-011 | 24/11 | C6 | 1702 | 70 | IMP | PU | 0,6 h | En la migración `0001_esquema_inicial.py`, escrita a mano, `etapa_trabajo.estado` quedó sin `nullable=False`; en `models.py` es NOT NULL. Lo detectó `test_migracion_igual_a_modelos_sqlite` (y la misma prueba en PostgreSQL con `compare_metadata`). Al corregirlo se ajustó la prueba para ignorar en SQLite un `modify_default` falso de las claves IDENTITY, que SQLite no refleja. | Yimis (prueba `test_db_migracion.py`) | Yimis | `fce2b06` |
| D-012 | 24/11 | C6 | 1702 | 100 | IMP | EJE | 0,3 h | `scripts/postgres_local.sh` no arrancaba el servidor: la ruta del socket Unix dentro de `.pgdata/` medía 111 bytes y el límite es 107. Ahora el clúster escucha solo por TCP en localhost (`unix_socket_directories=''`). | Yimis (al iniciar el clúster) | Yimis | `8b81ca8` |
| D-013 | 24/11 | C6 | 1703 | 50 | IMP | PU | 0,5 h | El manejador del formato común de error se registró para `fastapi.HTTPException`; el 404 de una ruta inexistente lo lanza Starlette con su propia clase, así que salía `{"detail": "Not Found"}`. Prueba: `test_ruta_inexistente_devuelve_404_con_detalle`. Ahora se registra para `starlette.exceptions.HTTPException`. | Yeison (prueba `test_salud.py`) | Yeison | `e44d5ec` |
| D-014 | 24/11 | C6 | 1704 | 20 | IMP | COMP | 0,1 h | `Layout.jsx` importaba `./EstadoAPI.jsx` y el archivo es `EstadoApi.jsx`; en Linux no lo encuentra y `npm run build` fallaba («Could not resolve "./EstadoAPI.jsx"»). Se hicieron tres commits sin compilar. | Sergio (`npm run build`) | Sergio | `c1104d9` |
| D-015 | 24/11 | C6 | 1701 | 10 | REQ | REV | 0,4 h | El análisis de impacto describía mal la pantalla de inicio (CU00) y no mencionaba el menú lateral; el riesgo 8 figuraba «Cerrado» con estrategia distinta a la del Acta, y el informe al docente decía «16 días de trabajo» (son días calendario). | Juan (revisión contra pantallas y Acta) | Juan | `2a8d817` |
| D-016 | 24/11 | C6 | 1702 | 40 | IMP | REV | 0,1 h | `config.py` tenía `max_upload_mb = 500`; RF-03 pide 50 MB por archivo y 150 MB por estudio. Se agregó `max_estudio_mb`. | Fernando (al escribir el contrato) | Yimis | `9ea8a5d` |
| D-017 | 24/11 | C6 | 1700 | 50 | DIS | REV | 0,2 h | El contrato de la API definía el error como `{"detail": ...}`, pero la API (1703) y el cliente de la interfaz (1704) usan `{"detalle": ...}`, con `campos` en el 422. Se igualó el contrato. | Yimis (revisión de integración) | Fernando | `940846c` |
| D-018 | 24/11 | C6 | 1700 | 10 | DIS | REV | 0,3 h | El lanzamiento y el contrato daban RF-05 por cubierto con el `MetadataValidator`, que no revisa metadatos; el contrato pedía validar antes de guardar y a la vez registrar el estudio rechazado; y el criterio para abrir lo condicionado no coincidía con el del análisis de impacto. RF-05 pasa a la 1705. | Yimis (revisión de integración) | Fernando | `76a4507` |
| D-019 | 24/11 | C6 | 1701 | 10 | REQ | REV | 0,3 h | El análisis de impacto hablaba de cuatro etapas (son cinco, con evaluación) y de un estado «Error» (es `fallido`), ponía el punto de decisión el 26/11 al final de la tarde con CU04 incluido (CU04 va el 27/11) y fechas distintas del lanzamiento para el postmortem del ciclo 6 y RR-01. | Yimis (revisión de integración) | Juan | `76b4ea5` |
| D-020 | 25/11 | C6 | 1707 | 80 | IMP | PU | 0,2 h | `AlmacenamientoPrivado.guardar` devolvía la ruta absoluta en disco y no la ruta relativa a `storage_dir`, que es la que pide RB-02 para la base. Fallaron `test_guarda_con_ruta_relativa_y_sha256` y dos pruebas de repositorios (`RepositorioArchivos.registrar` rechaza rutas absolutas). | Yimis (pruebas de almacenamiento) | Yimis | `6344072` |
| D-021 | 25/11 | C6 | 1706 | 50 | IMP | PU | 0,1 h | El cliente de la interfaz enviaba la imagen en el campo `archivo` del multipart y el contrato (4.4) pide `archivos`: toda carga habría dado 422 «Seleccione al menos un archivo de imagen.». `npm run build` no lo detecta; se vio con una prueba del cliente contra una API mínima del contrato. | Sergio (prueba del cliente en node) | Sergio | `dce7ba2` |
| D-022 | 25/11 | C6 | 1705 | 80 | IMP | PU | 0,6 h | RF-05: la cabecera NIfTI se limpiaba en memoria, pero se guardaban los bytes originales, así que el archivo en disco conservaba `descrip`, `aux_file`, `intent_name` y `db_name`. Prueba: `test_rf05_cabecera_guardada_sin_texto_libre`. Ahora se guarda el NIfTI limpio y la prueba comprueba también que vóxeles y matriz no cambian. | Yeison (prueba `test_estudios.py`) | Yeison | `8b5feea` |
| D-023 | 26/11 | C6 | 1711 | 80 | IMP | PU | 0,3 h | Cuando una etapa del pipeline fallaba, el observador del servicio de procesamiento solo escribía la hora de fin y la etapa quedaba `en proceso` (el trabajo sí quedaba `fallido`). Fallaron `test_fallo_en_una_etapa` y `test_fallo_inesperado_no_muestra_datos_internos`. Ahora la etapa queda `fallido` y, si el error no lo avisó el pipeline, se cierra igual. | Yimis (pruebas del servicio) | Yimis | `c9a3c3a` |
| D-024 | 26/11 | C7 | 1801 | 10 | DIS | REV | 0,1 h | En `riesgos_residuales.md`, el riesgo 7 contaba D-022 entre los defectos de interfaz; en el LOGD es tipo 80 (función). | Juan (verificación contra el LOGD) | Juan | `343fed5` |
| D-025 | 26/11 | C6 | 1709 | 80 | IMP | INT | 0,5 h | El 409 «El estudio ya tiene un procesamiento pendiente o en curso.» solo miraba si el último trabajo estaba `en proceso`, no los `pendiente`: un segundo «Procesar» seguido creaba otro trabajo. Se vio al procesar prostate_13 por la API y lo confirmaron `test_procesar_con_trabajo_pendiente_da_409` y otra prueba. | Yeison (prueba por la API) | Yeison | `08af627` |
| D-026 | 26/11 | C6 | 1710 | 80 | IMP | PU | 0,2 h | Al salir de la pantalla de estado con una respuesta en camino, la consulta periódica seguía llamando a `GET /api/trabajos/{id}` cada 2 s, porque no miraba si se había detenido después del `await`. Prueba del cliente en node: «siguió consultando la API tras detener: 3 llamadas». | Sergio (prueba del cliente) | Sergio | `74752bc` |
| D-027 | 26/11 | C6 | 1711 | 80 | DIS | INT | 0,2 h | Ningún componente marcaba el estudio como `no compatible` cuando fallaba el control de calidad, como pide el contrato (4.4); el 409 «no compatible» de la API nunca se alcanzaba. Ahora lo marca el servicio en la misma transacción del fallo. | Yeison (al integrar la 1709) | Yimis | `94bb45c` |
| D-028 | 26/11 | C6 | 1711 | 80 | IMP | REV | 0,4 h | `procesar_siguiente()` cerraba la sesión del `SELECT … FOR UPDATE SKIP LOCKED` antes de marcar el trabajo `en proceso`, así que el bloqueo no protegía nada: con dos procesos ambos podían tomar el mismo trabajo. Prueba con dos sesiones contra PostgreSQL: «el segundo proceso tomó el mismo trabajo que el primero». | Yeison (revisión del código de la 1711) | Yimis | `a09077b` |
| D-029 | 26/11 | C6 | 1708 | 60 | IMP | PU | 0,1 h | La prueba de integración `test_esquema_creado_por_la_migracion` esperaba la revisión `0001` fija y falló al agregar la migración `0002` («assert '0002' == '0001'»). | Yimis (pruebas con PostgreSQL) | Yimis | `a09077b` |
| D-030 | 27/11 | C6 | 1713 | 80 | IMP | PU | 0,1 h | La validación del índice del corte usaba `0 <= indice <= cortes` y no `< cortes`: con `indice == cortes` el renderizador lanzaba `IndexError` y la API respondía 500 en vez de 422. Prueba `test_corte_fuera_de_rango_da_422` (`assert 500 == 422`). | Yeison (prueba `test_corte_fuera_de_rango_da_422`) | Yeison | `daee4dd` |
| D-031 | 27/11 | C6 | 1713 | 80 | IMP | PU | 0,2 h | El visor de CU04 creaba una URL con `URL.createObjectURL` por cada PNG de corte y nunca la liberaba; tras 6 cambios de corte quedaban 12 URLs vivas en vez de 2. Prueba del visor en jsdom. | Sergio (prueba del visor en jsdom) | Sergio | `e146119` |
| D-032 | 27/11 | C6 | 1715 | 50 | IMP | PU | 0,2 h | El script de RR-01 leía Dice e IoU de `GET /api/trabajos/{id}/resultado`, que todavía no estaba integrado en `desarrollo` (es de la 1713): respondía 404 y el script fallaba con `TypeError`. Ahora, si la ruta no existe, los toma del detalle del estudio comprobando el trabajo. | Fernando (pruebas del script) | Fernando | `10b1645` |
| D-033 | 27/11 | C7 | 1801 | 10 | DIS | REV | 0,1 h | En `registro_decisiones.md`, la evidencia de RD-06 citaba `fuentes/1.3.2.4b_justificacion_arquitectura_software.md`, una ruta que no existe desde la raíz; el archivo está en `docs/ejecucion/fuentes/`. | Juan (revisión de calidad de la documentación, 1806) | Juan | Commit de la revisión de calidad (1806) |
| D-034 | 28/11 | C7 | 1824 | 80 | IMP | PU | 0,2 h | `malla_de_mascara()` sumaba a los índices de vóxel solo el origen de la afín (`afin[:3, 3]`): los vértices de la malla del visor 3D no quedaban en mm, porque no se aplicaban el espaciado ni la orientación. Ahora se aplica la afín completa. Lo detectó `backend/tests/api/test_malla.py` (`test_vertices_en_mm_segun_el_espaciado`). | Sergio (prueba `test_malla.py`) | Sergio | `6ce418b` |
| D-035 | 28/11 | C7 | 1822 | 80 | IMP | PU | 0,2 h | `leer_zip_dicom()` ordenaba los cortes de la serie por el nombre del archivo y no por su posición en el espacio: un .zip con los nombres en otro orden daba un volumen con los cortes revueltos. Ahora GDCM los ordena por `ImagePositionPatient`. | Yimis (prueba `test_ordena_los_cortes_por_posicion`) | Yimis | `a98c9a1` |
| D-036 | 29/11 | C7 | 1823 | 80 | IMP | PU | 0,2 h | El contexto del asistente (CU06) tomaba el trabajo por su número sin mirar el dueño: con el id de un trabajo ajeno, `POST /api/asistente` respondía 200 con datos de ese trabajo en vez de 404. | Juan (prueba `test_trabajo_ajeno_da_404`) | Juan | `15f68ee` |
| D-037 | 29/11 | C7 | 1822 | 80 | IMP | PU | 0,2 h | En la carga de DICOM, el límite de 150 MB del estudio (RF-03) sumaba el NIfTI convertido y no el .zip que se subió. Ahora cuenta los bytes subidos (`tamano_subido`). | Yeison (prueba `test_limite_del_estudio_cuenta_el_zip_y_no_el_nifti_convertido`) | Yeison | `4102a4e` |
| D-038 | 29/11 | C7 | 1822 | 100 | IMP | PU | 0,4 h | Las pruebas de DICOM dejaban el locale del proceso en «C», porque GDCM lo cambia al escribir los tags de las series sintéticas; las pruebas que corrían después leían archivos en ASCII y fallaban. Ahora las pruebas restauran el locale (`_conservar_locale`). | Yeison (al correr la suite con sus pruebas de DICOM) | Yimis | `092010a` |
| D-039 | 29/11 | C7 | 1825 | 100 | IMP | EJE | 0,2 h | `scripts/arrancar_demo.sh` entraba en `backend/` antes de resolver las rutas: con rutas relativas (datos, pesos, interfaz compilada) la demo no las encontraba y fallaba al arrancar. Ahora las fija como absolutas antes de entrar. | Yimis (al arrancar la demo con rutas relativas) | Yimis | `45c1def` |
| D-040 | 29/11 | C7 | 1826 | 80 | IMP | PU | 0,1 h | `GET /api/trabajos/{id}/exportar` buscaba el trabajo con `RepositorioTrabajos.obtener`, que no filtra por dueño: cualquier usuario con sesión descargaba el .zip del resultado de otro (fuga de resultados entre usuarios). Ahora usa `_trabajo_o_404`, como resultado, corte y malla. | Yeison (prueba `test_exportar_ajeno_o_inexistente_da_404`) | Yeison | `7894675` |
| D-041 | 29/11 | C7 | 1818 | 40 | IMP | PS | 0,1 h | (H1 del humo) La API (`/api/salud`) y la interfaz decían `0.6.0` en la versión del ciclo 7. Ahora dicen `0.7.0`; verificado en CP-REG-04 sobre `fc70c4d`. | Fernando (humo CP-REG-04, 1810, `reports/pruebas/humo_2026-11-29.md`) | Yeison | `2a6d220` |
| D-042 | 29/11 | C7 | 1818 | 80 | IMP | PS | 0,1 h | (H2 del humo) Con la sesión iniciada, el menú seguía mostrando «Acceso». Ahora el enlace solo aparece sin sesión; verificado en CP-REG-04. | Fernando (humo CP-REG-04, 1810) | Juan | `bcaa058` |
| D-043 | 29/11 | C7 | 1818 | 50 | IMP | PS | 0,2 h | (D-01 de compatibilidad, media) A 1280×720, en Chromium y Firefox, el botón flotante del asistente tapaba la mitad inferior de «Cargar estudio»: al pulsar el centro se abría el asistente. Verificado en la regresión con el recorrido a 1280×720 sin elementos tapados. | Sergio (CP-COM-01, 1813, `reports/compatibilidad/compatibilidad_2026-11-29.md`) | Sergio | `9ce5d41` |
| D-044 | 29/11 | C7 | 1818 | 50 | IMP | PS | — (dentro de la corrección de D-043) | (D-02 de compatibilidad, baja) A 1280×720 el mismo botón flotante tapaba el valor de «Tiempo total» en el panel «¿Qué estoy viendo?» de la ROI. | Sergio (CP-COM-01, 1813) | Sergio | `9ce5d41` |
| D-045 | 29/11 | C7 | 1818 | 50 | IMP | PS | — (dentro de la corrección de D-043) | (D-03 de compatibilidad, baja) A 1920×1080 el contenido (`main`, `max-width: 1280px`) quedaba pegado a la izquierda y no centrado. | Sergio (CP-COM-01, 1813) | Sergio | `9ce5d41` |
| D-046 | 29/11 | C7 | 1818 | 90 | IMP | PS | 0,5 h | (D-REN-01, media) Mientras la API recibía la carga de un estudio, dejaba de responder a todas las demás peticiones unos 5,5 s (un sondeo de `/api/salud` esperó 5522 ms), porque la limpieza, la compresión y el guardado corrían en el bucle de eventos. CP-CAR-01 y CP-CAR-02 no pasaban (p95 de la consulta de estado de 5,8 s y 6,1 s, criterio ≤ 1 s). Ahora la carga corre en un hilo (prueba `test_carga_no_bloquea.py`). Verificado en la segunda corrida sobre `c51cfc6`: p95 de 23 ms en ambos casos y espera máxima de `/api/salud` de 1,7 ms. | Fernando (CP-CAR-01 y CP-CAR-02, 1815, `reports/rendimiento/carga_2026-11-29.md`) | Yeison | `64cac1c` |
| D-047 | 29/11 | C7 | 1818 | 80 | DIS | — | — | (D-SEG-01, media) Sin límite de intentos de acceso: 20 ingresos fallidos seguidos sin bloqueo ni retardo (CP-SEG-10 no aprobado). | Juan (CP-SEG-10, 1812, `reports/seguridad/seguridad_2026-11-29.md`) | — | Abierto: riesgo residual RT-14, aceptado por Yimis en la 1818 |
| D-048 | 29/11 | C7 | 1818 | 30 | IMP | — | — | (D-SEG-04, media) starlette 0.41.3 y python-multipart 0.0.20 tienen avisos de DoS que se alcanzan desde la API (`FileResponse` con `Range`, formularios y multipart sin límites; CP-SEG-09). | Juan (CP-SEG-09, 1812, pip-audit) | — | Abierto: riesgo residual RT-15, aceptado por Yimis en la 1818 |
| D-049 | 29/11 | C7 | 1818 | 90 | IMP | — | — | (D-SEG-02, baja) La interfaz y la API no envían `Content-Security-Policy`, `X-Frame-Options`/`frame-ancestors`, `X-Content-Type-Options: nosniff` ni `Referrer-Policy` (ZAP, CP-SEG-08). | Juan (CP-SEG-08, 1812, OWASP ZAP) | — | Abierto: riesgo residual RT-18, aceptado por Yimis en la 1818 |
| D-050 | 29/11 | C7 | 1818 | 90 | IMP | — | — | (D-SEG-03, baja) `/docs`, `/redoc` y `/openapi.json` quedan públicos en la demo, y `/docs` carga Swagger UI desde un CDN. | Juan (CP-SEG-08, 1812) | — | Abierto: riesgo residual RT-18, aceptado por Yimis en la 1818 |
| D-051 | 29/11 | C7 | 1818 | 80 | IMP | — | — | (D-SEG-05, baja) Un método no permitido sobre una ruta de la API (`PUT /api/salud`) da 404 en vez de 405 cuando la interfaz está montada en `/`. Es cosmético. | Juan (CP-SEG-08, 1812) | — | Abierto: riesgo residual RT-18, aceptado por Yimis en la 1818 |
| D-052 | 29/11 | C7 | 1818 | 80 | DIS | — | — | (D-SEG-06, baja) Se pueden enumerar alias con `/api/acceso/verificar` y con la respuesta distinta de `/api/acceso` para un alias que no existe. Es así por diseño de CU01 (primer acceso con confirmación). | Juan (CP-SEG-10, 1812) | — | Abierto: riesgo residual RT-14, aceptado por Yimis en la 1818 |
| D-053 | 29/11 | C7 | 1818 | 80 | IMP | — | — | (D-EST-01, media) Si PostgreSQL se cae mientras un trabajo está en curso, el trabajo queda `en proceso` hasta reiniciar la API: `_fallar` también falla con `OperationalError`, no se marca como fallido y el estudio no se puede volver a procesar (CP-EST-03, trabajo 227). | Fernando (CP-EST-03, 1816, `reports/rendimiento/estres_2026-11-29.md`) | — | Abierto: riesgo residual RT-16, aceptado por Yimis en la 1818 |
| D-054 | 29/11 | C7 | 1818 | 90 | IMP | — | — | (D-EST-02, baja) 10 subidas grandes rechazadas a la vez suben la memoria de uvicorn en unos 1,6 GB (a 2,9 GB), que se retienen varios minutos (CP-EST-02). Todas se rechazan bien. | Fernando (CP-EST-02, 1816) | — | Abierto: riesgo residual RT-17, aceptado por Yimis en la 1818 |
| D-055 | 29/11 | C7 | C2 | 60 | IMP | PS | 0,2 h | El generador de `.zip` de prueba (`reports/seguridad/generar_zips_dicom_prueba.py`) no creaba rutas absolutas: `ZipFile.write` quita la «/» inicial y el «.zip absoluto» salía con rutas relativas seguras, así que la API lo aceptaba con razón. Con `ZipInfo` y la ruta `/tmp/…` de verdad, la API responde 422 (CP-SEG-06). | Juan (CP-SEG-06, C2, `reports/seguridad/seguridad_2026-11-29_fase_c.md`) | Juan | `529a6a7` |
| D-056 | 29/11 | C7 | C4 | 50 | IMP | PS | 0,2 h | La aplicación no tenía ícono: Edge pide `/favicon.ico`, la API responde 404 y la consola registra el error (CP-COM-02 fallaba en «Sin errores en la consola»). Se agregó `favicon.svg` con su `<link rel="icon">`; verificado en los 4 navegadores. | Sergio (CP-COM-02, C4, `reports/compatibilidad/compatibilidad_2026-11-29_fase_c.md`) | Sergio | `130ff67` |
| D-057 | 29/11 | C7 | C3 | 90 | IMP | — | — | (baja) Después de la carga de estrés, uvicorn retiene unos 320 a 385 MB que no devuelve en reposo: 1363 a 1425 MB frente a la línea base de 1040 MB (CP-EST-04 no cumple el ±10 % de memoria). Lejos del límite de 4 GB; la API sigue respondiendo y el humo pasa. | Fernando (CP-EST-04, C3, `reports/rendimiento/carga_estres_2026-11-29_fase_c.md`) | — | Abierto: riesgo residual RT-17 (ampliado), aceptado por Yimis (RD-41) |
| D-058 | 29/11 | C7 | 1817 | 50 | DIS | PS | 0,3 h | (HE-01 y HE-02 de la heurística) A 1366×768 el botón flotante «¿Necesitas ayuda?» tapaba contenido: «Cargar estudio» antes de desplazar la página y texto del panel de la ROI. El recorrido automático no lo veía porque baja hasta el final antes de pulsar. Ahora el botón va en la franja del aviso fijo, a su derecha. | Sergio y Juan (evaluación heurística, 1817, `reports/usabilidad/evaluacion_heuristica_2026-11-29.md`) | Sergio | `857b6d4` |
| D-059 | 29/11 | C7 | 1817 | 50 | DIS | PS | — (dentro de D-058) | (HE-03) Con el estudio completado, el indicador de pasos seguía en «Procesar» y «Ver resultado» era un botón secundario bajo el pliegue. Ahora marca «Visualizar» y «Ver resultado» es el botón principal. | Sergio y Juan (heurística, 1817) | Sergio | `857b6d4` |
| D-060 | 29/11 | C7 | 1817 | 10 | IMP | PS | — (dentro de D-058) | (HE-05) «Mis estudios» vacío decía «Solo archivos NIfTI», pero la carga también acepta DICOM en `.zip`. | Sergio y Juan (heurística, 1817) | Sergio | `857b6d4` |
| D-061 | 29/11 | C7 | C3 | 60 | IMP | PS | 0,2 h | Sin los NIfTI convertidos de PROMISE12, `scripts/verificar_fuga.py` informaba «0 casos compartidos» como si hubiera comparado. Ahora escribe «No se comparó» con las cantidades (CP-REG-02). | Fernando (CP-REG-02, C3, `reports/pruebas/regresion_2026-11-29_fase_c.md`) | Fernando | `2281492` |
| D-062 | 29/11 | C7 | 1827 | 50 | IMP | PS | 0,1 h | Con el acceso fuera del marco, el indicador de la API pedía `/api/salud` justo al entrar; si la página se recargaba en ese instante, WebKit registraba la petición cancelada como error de consola («due to access control checks») y el recorrido fallaba en «Sin errores en la consola». La consulta ahora sale un momento después de montar y se cancela si se sale antes. | Yimis (humo de cierre sobre `desarrollo`, WebKit 27.2) | Yimis | `aadd413` |

## Resumen por ciclo

| Ciclo | Defectos | Inyectados en | Removidos en | Tipos | Tiempo total de corrección | Rendimiento de revisión (% encontrados antes de PU) |
|---|---:|---|---|---|---:|---|
| H002 | 1 | REQ 1 | REV 1 | 10: 1 | 0,3 h | 1 de 1 (100 %) |
| C1 | 2 | IMP 1, DIS 1 | REV 2 | 80: 1, 10: 1 | 0,5 h | 2 de 2 (100 %) |
| C2 | 3 | IMP 2, DIS 1 | PU 2, REV 1 | 60: 1, 80: 1, 50: 1 | 1,7 h | 1 de 3 (33 %) |
| C3 | 1 | IMP 1 | PU 1 | 80: 1 | 2,5 h | 0 de 1 (0 %) |
| C4 | 1 | IMP 1 | PU 1 | 50: 1 | 0,5 h | 0 de 1 (0 %) |
| C5 | 2 | IMP 2 | PU 1, EJE 1 | 80: 2 | 0,2 h (D-010 dentro de 1602) | 0 de 2 (0 %) |
| C6 | 21 | IMP 16, DIS 3, REQ 2 | PU 11, REV 6, INT 2, EJE 1, COMP 1 | 80: 9, 50: 4, 10: 3, 20: 1, 40: 1, 60: 1, 70: 1, 100: 1 | 5,9 h | 6 de 21 (29 %) |
| C7 (al 29/11, con la ampliación y las fases B y C) | 31 | IMP 25, DIS 6 | PS 13, PU 6, REV 2, EJE 1; 9 abiertos | 80: 10, 50: 7, 90: 5, 10: 3, 60: 2, 100: 2, 30: 1, 40: 1 | 3,6 h | 2 de 31 (6 %) |
| **Acumulado** | 62 | | | | 15,2 h | 12 de 62 (19 %) |

**Defectos por fase (acumulado):**

| Fase | Inyectados | Removidos |
|---|---:|---:|
| REQ | 3 | 0 |
| DIS | 11 | 0 |
| IMP | 48 | 0 |
| REV | 0 | 12 |
| EJE | 0 | 3 |
| PU | 0 | 22 |
| COMP | 0 | 1 |
| INT | 0 | 2 |
| PS | 0 | 13 |
| Sin remover (abiertos) | — | 9 |
| **Total** | **62** | **62** |

**Defectos por tipo (acumulado):**

| Tipo | Cantidad |
|---|---:|
| 10 Documentación | 8 |
| 20 Sintaxis | 1 |
| 30 Construcción / paquetes | 1 |
| 40 Asignación | 2 |
| 50 Interfaz | 13 |
| 60 Chequeo | 4 |
| 70 Datos | 1 |
| 80 Función | 24 |
| 90 Sistema | 5 |
| 100 Entorno | 3 |
| **Total** | **62** |

Rendimiento de revisión = defectos encontrados en revisión (REV) / defectos totales del ciclo. D-006 cuenta como encontrado en REV (revisión del PR #17); se corrigió en el diseño (PR #50) y en la implementación (1710), y quedó cerrado el 27/11/2026 tras verificarlo en la 1714. Su tiempo de corrección va dentro de esas tareas, así que no suma al tiempo de C2.

En el ciclo 7, el rendimiento de revisión baja a 6 % (2 de 31) porque casi todos los defectos de la ampliación se encontraron en las pruebas unitarias de la propia tarea (6) o en la fase B (6 corregidos y 8 abiertos). El tiempo de C7 suma solo los defectos corregidos con tiempo propio; D-044 y D-045 van dentro de D-043. Los 8 abiertos (D-047 a D-054) no suman tiempo: Yimis decidió en la 1818 corregir solo lo crítico, lo alto o lo que impide la demostración (RD-37), y los demás quedan como riesgos residuales.

En la fase C (D-055 a D-061) todos los defectos salieron de las pruebas del sistema: 2 están en herramientas de prueba (el generador de `.zip` y `verificar_fuga.py`), 4 en la interfaz y 1 es la memoria retenida de uvicorn. El tiempo suma D-055, D-056, D-058 y D-061 (0,9 h); D-059 y D-060 van dentro de D-058, y D-057 queda abierto (RT-17, RD-41).

D-062 se encontró en el humo de cierre de la versión 0.7.1 sobre `desarrollo`, después de integrar el rediseño de la interfaz; se corrigió antes de la etiqueta `v0.7.1` (`aadd413`, tarea 1827, RD-43).
