# Carga y estrés repetidos sobre la versión final (CP-CAR-03, CP-EST-01 a CP-EST-04) · 29/11/2026

Fase C del Plan de Pruebas v1.2 (tarea C3, RD-40). Responsables: Fernando Angulo (Tester) y Yeison Bolaños
(Desarrollador, escenarios de Locust y herramientas de estrés). Uso académico y experimental; los resultados de
Prosta-AI no son un diagnóstico. Solo los 5 casos públicos de prueba de MSD Task05 y archivos sintéticos (ruido o
ceros), con cuentas de alias aleatorio.

| Dato | Valor |
|---|---|
| Fecha | 29/11/2026, de 12:02 a 12:43 |
| Versión probada | `v0.7-ciclo7` (`2e7c6b9`, el mismo código de `c51cfc6`), API `0.7.0`. Ya incluye la corrección de D-REN-01 (la carga no bloquea la API) |
| Por qué se repite | En la fase B, CP-CAR-03 y el estrés se midieron sobre `fc70c4d`, antes de corregir D-REN-01, y quedaron para la fase C (RP-12) |
| Equipo y SO | AMD Ryzen 5 5600G (12 hilos), 30,7 GB de RAM, sin GPU (inferencia en CPU); Arch Linux, núcleo 7.3.6 |
| Resultado | **CP-CAR-03 pasa** (ahora sin observación); **CP-EST-01 pasa**; **CP-EST-02 pasa**; **CP-EST-03 pasa en parte** (D-053, igual que en la fase B); **CP-EST-04 pasa en parte** (humo bien; memoria fuera del ±10 %, D-057) |
| Datos | `reports/rendimiento/carga_estres_2026-11-29_fase_c/` |

## Condiciones

- API en modo normal: uvicorn de un solo proceso en `127.0.0.1:8091` desde `backend/` de la etiqueta, sobre
  PostgreSQL 18.7 local (puerto 5434, base nueva `prosta_carga` con `alembic upgrade head` hasta `0002`),
  almacenamiento en una carpeta temporal, asistente por reglas y la tarea en segundo plano (un trabajo a la vez, en CPU).
  Modelo `prostate_mri_anatomy` 0.3.6 desde la carpeta de pesos local.
- Locust 2.47.0 en un entorno aparte con `tests/carga/escenarios_fase_c.py`, que hereda las dos clases de
  `tests/carga/locustfile.py` sin cambiarlas. Comando base: `locust -f tests/carga/escenarios_fase_c.py --headless
  -r 1 --stop-timeout 300 --host http://localhost:8091 --csv … --csv-full-history`.
- Errores 5xx contados en Locust (`*_failures.csv`) y en el registro de uvicorn de cada ventana.
- CPU y memoria: `tests/carga/monitor_proc.py` cada 5 s (`*_monitor.csv`).
- Locust redondea los percentiles a dos cifras significativas.

### Desviaciones

- **RP-06:** Locust corrió en el mismo equipo que la API. Usó en promedio entre 1,8 % y 3,4 % de un hilo (máximo
  6,6 %).
- **Otra carga en el equipo.** Con el muestreador se estimó la CPU que no era ni de uvicorn ni de Locust (incluye a
  PostgreSQL y al escritorio): CP-CAR-03, media 7,3 % (máximo 20,6 %); CP-EST-01, media 10,5 % (máximo 40,4 %; 7 de
  196 muestras por encima del 25 %, al final, mientras se vaciaba la cola); CP-EST-03, media 15,9 % (máximo 94 %; 24
  de 132 muestras por encima del 25 %). Pasada la una menos diez corrió además en el equipo otra carga ajena pesada
  (unos 11 núcleos), que solo coincidió con un ciclo auxiliar de memoria de CP-EST-04; ese ciclo no se usa para medir
  tiempos.
- **Línea base de memoria** tomada después de CP-CAR-03 y no después de CP-CAR-01 y 02, como en la fase B (ver
  CP-EST-04).

## CP-CAR-03 · 10 usuarios que navegan y 1 que procesa (10 min, de 12:02:30 a 12:12:38)

Los que navegan entran con una cuenta de prueba que ya tenía 3 estudios completados (`PROSTA_CARGA_ALIAS`).

| Petición | Peticiones | Fallos | p50 (ms) | p95 (ms) | Máximo (ms) | p95 en la fase B (ms) |
|---|---:|---:|---:|---:|---:|---:|
| `POST /api/acceso` | 11 | 0 | 200 | 210 | 205 | 230 |
| `POST /api/acceso/verificar` | 11 | 0 | 3 | 15 | 15 | 5.100 |
| `POST /api/estudios` (carga) | 28 | 0 | 5.000 | 6.900 | 6.995 | 6.800 |
| **`GET /api/estudios` (historial)** | 1656 | 0 | 8 | **28** | 130 | **4.600** |
| `GET /api/estudios/[id]` | 1656 | 0 | 5 | 23 | 111 | 29 |
| `POST /api/estudios/[id]/procesar` | 28 | 0 | 8 | 13 | 15 | 49 |
| `GET /api/trabajos/[id]` (estado) | 198 | 0 | 8 | 28 | 132 | 24 |
| `GET /api/trabajos/[id]/corte/[i]` | 8415 | 0 | 10 | 30 | 94 | 34 |
| `GET /api/trabajos/[id]/resultado` | 1683 | 0 | 6 | 27 | 103 | 32 |
| **«procesar→completado»** | 27 | 0 | 14.000 | 18.000 | **18.180** | 16.000 |

13 713 peticiones, **0 fallos y 0 respuestas 5xx**. CPU total: media 36,8 %, máximo 71,6 %. RSS máximo de uvicorn:
1964 MB. La observación de la fase B (historial con p95 de 4,6 s, porque la carga bloqueaba la API) desaparece con
la corrección de D-REN-01. **Pasa.**

## Línea base de memoria

Con la API en reposo, el modelo cargado y después de CP-CAR-03 (12:12:59, 10 muestras de 1 s): **RSS de uvicorn =
1040 MB**. Es la referencia de CP-EST-04 (±10 % = 936 a 1144 MB).

## CP-EST-01 · Rampa de usuarios que procesan (de 12:13:01 a 12:29:24)

`escenarios_fase_c.py` con `PROSTA_FASE_C=EST01`: 5, 10, 15 y 20 usuarios, 3 min por escalón, y luego la espera a
que terminaran los trabajos en curso. Cada trabajo con su hora de fin y su duración en `cp-est-01_trabajos.csv`
(tomado de la tabla `trabajo`).

| Escalón (según la hora de fin) | Trabajos | Mínimo | Media | Máximo | Más de 120 s |
|---|---:|---:|---:|---:|---:|
| 5 usuarios (0 a 3 min) | 13 | 10,5 s | 46,1 s | 65,9 s | 0 |
| 10 usuarios (3 a 6 min) | 13 | 56,9 s | 85,4 s | 127,5 s | 3 |
| 15 usuarios (6 a 9 min) | 14 | 122,1 s | 131,0 s | 158,9 s | 14 |
| 20 usuarios (9 a 12 min) | 12 | 172,9 s | 188,5 s | 203,5 s | 12 |
| Al detenerse (cola restante) | 20 | 208,3 s | 251,3 s | 273,8 s | 20 |

| Petición | Peticiones | Fallos | p50 (ms) | p95 (ms) | Máximo (ms) | p95 en la fase B (ms) |
|---|---:|---:|---:|---:|---:|---:|
| `POST /api/estudios` (carga) | 72 | 0 | 7.000 | 8.900 | 9.352 | 32.000 |
| `POST /api/estudios/[id]/procesar` | 72 | 0 | 14 | 30 | 35 | 12.000 |
| **`GET /api/trabajos/[id]`** | 5411 | 0 | 10 | **28** | 157 | **6.100** |
| `GET /api/trabajos/[id]/resultado` | 71 | 0 | 96 | 200 | 309 | 220 |
| Todas | 6092 | 0 | 11 | 50 | 274.142 | 7.000 |

- **Punto de quiebre de los 120 s: entre 10 y 15 usuarios que procesan sin pausa**, igual que en la fase B. El
  primer trabajo de más de 120 s (127,5 s) llegó con 10 usuarios; con 15, los 14 pasaron de 120 s. Sale de la
  capacidad de la cola (un trabajo cada 10 a 17 s), no de la API.
- **0 errores 5xx y 0 trabajos perdidos:** 72 «Procesar» y 72 trabajos `completado` en la base.
- Con D-REN-01 corregido, la consulta de estado ya no se bloquea: p95 de 28 ms y máximo de 157 ms (en la fase B,
  6,1 s y 31,8 s).
- CPU total: media 59,5 %, máximo 88,4 %. RSS máximo de uvicorn: 2063 MB. **Pasa.**

## CP-EST-02 · Archivos y estudios demasiado grandes (de 12:29:42 a 12:30:47)

`tests/carga/estres_subidas.py`: un `imagen.nii` de ruido de 60 MB y un `imagen.nii.gz` de 0,95 MB que se descomprime
a 219 MB, 10 subidas simultáneas de cada uno, con un sondeo de `GET /api/estudios` cada 0,25 s.

| Prueba | Respuestas | Tiempo de las 10 | Sondeo |
|---|---|---:|---|
| 10 × archivo de 60 MB | 10 × **422** «El archivo supera el máximo de 50 MB.» | 0,55 s | 7 de 7 con 200, p95 12,3 ms |
| 10 × estudio de 219 MB descomprimido | 10 × **422** «El archivo descomprimido es demasiado grande.» | 1,07 s | 5 de 5 con 200, p95 6,4 ms, máximo 813 ms |

- **La API siguió respondiendo**, y `GET /api/salud` al final dio `{"estado":"ok","version":"0.7.0"}`.
- **No quedaron archivos a medias:** el almacenamiento tenía 515 archivos y 792 MB antes y después, `/tmp` quedó
  igual y la cuenta de prueba quedó con el historial vacío.
- Memoria: la RSS de uvicorn pasó de 1327 MB a 2881 MB con las subidas de 219 MB y seguía en 2881 MB un minuto
  después. Es lo mismo que D-054 (RT-17). **Pasa.**

## CP-EST-03 · Caída de PostgreSQL con usuarios activos (de 12:30:50 a 12:41:51)

6 usuarios (3 procesan y 3 navegan, `PROSTA_FASE_C=EST03`) y la sonda `tests/carga/sonda_estres.py` cada segundo.
PostgreSQL se detuvo con `pg_ctl stop -m fast` a las 12:32:20 y se volvió a iniciar a las 12:33:21.

| Momento | Qué vio el usuario |
|---|---|
| Antes de la caída | 200 en todas las rutas |
| PostgreSQL detenido (60 s) | **500 con el mensaje genérico** «Ocurrió un error inesperado. Intente de nuevo más tarde.», sin detalles internos: 60 de 60 consultas con sesión en la sonda. En Locust, 144 fallos (90 en la consulta de estado, 51 en el historial y 3 en cortes), todos en la ventana de la caída. La sonda vio además 55 `ReadError` en `/api/salud` por la misma conexión, la observación ya conocida de la fase B |
| Al volver PostgreSQL | **La API se recuperó sola**: la primera consulta con sesión dio 200 a las 12:33:21 (7,5 ms), sin reiniciar uvicorn. Los trabajos 111 y 112, que esperaban en la cola, terminaron bien |
| Después | 0 fallos hasta el final |

- 202 respuestas 5xx en el registro de uvicorn, todas de la ventana de la caída.
- **D-053 se repite:** el trabajo 110, que estaba en curso cuando se cayó la base, quedó `en proceso` sin fecha de
  fin (`cp-est-03_eventos.txt`). Sigue aceptado en RT-16 (RD-37). Por ese trabajo colgado, Locust esperó hasta el
  `--stop-timeout` y la prueba terminó a las 12:41:51. **Pasa en parte**, igual que en la fase B.

## CP-EST-04 · Recuperación

| Comprobación | Criterio | Resultado |
|---|---|---|
| Humo: `tests/e2e/recorrido.mjs` en Chromium a 1366×768 con el modelo real, contra la misma API (interfaz con `vite preview` en `:4173` y `/api` hacia `:8091`) | Pasa en ≤ 2 min | **Pasa**: 16 de 16 pasos en 29 s (de 12:42:06 a 12:42:35), sin errores de consola |
| Memoria de uvicorn | ±10 % de la línea base (1040 MB) | **No cumple**: 1363 MB antes del humo y 1365 MB después (+31 %) |

Para saber si la memoria seguía creciendo, se midió otra vez en reposo a las 12:52 (1363 MB) y después de un ciclo
auxiliar de 5 usuarios durante 3 minutos: quedó en 1425 MB, estable durante dos minutos (`cp-est-04_meseta_rss.txt`).
Ese ciclo coincidió con la carga ajena del equipo y no se usa para medir tiempos.

**Defecto D-057 (baja):** después de la carga de estrés, uvicorn retiene unos 320 a 385 MB que no devuelve en reposo
(+31 % a +37 % sobre la línea base). Está lejos del límite de 4 GB de CP-REN-05, la API sigue respondiendo y el humo
pasa. En la fase B no se vio porque la línea base se tomó después de CP-CAR-01 y 02 (1229 MB), y el mismo nivel
(1313 a 1346 MB) quedaba dentro del ±10 %. Se acepta como riesgo residual ampliando RT-17 (RD-41). **Pasa en parte.**

## Conclusión

Con D-REN-01 corregido, la carga y el estrés dan mejores tiempos de respuesta que en la fase B: el p95 de la consulta
de estado baja de 4,6 a 6,1 s a 28 ms. Los criterios funcionales no cambian: 0 errores 5xx fuera de la caída de la
base, 0 trabajos perdidos y el mismo punto de quiebre (entre 10 y 15 usuarios). Lo que sigue abierto son D-053 (RT-16)
y la memoria retenida (D-054 y D-057, RT-17), ambos aceptados.
