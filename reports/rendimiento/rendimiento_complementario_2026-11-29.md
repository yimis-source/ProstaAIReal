# Rendimiento complementario (CP-REN-04, CP-REN-05) · 29/11/2026

Tarea 1814 del ciclo 7 ampliado (RD-36), fase B del Plan de Pruebas v1.0. Responsable: Fernando Angulo (Tester).
Uso académico y experimental; los resultados de Prosta-AI no son un diagnóstico. Solo casos públicos de MSD Task05
(`prostate_13`, `prostate_17`, `prostate_28`, `prostate_34`, `prostate_44`), sin datos de personas.

| Dato | Valor |
|---|---|
| Fecha | 29/11/2026 |
| Commit probado | `fc70c4d`, integración local de `desarrollo` con las ramas de Yimis, Yeison, Juan y Sergio; API `0.7.0` |
| Equipo y SO | AMD Ryzen 5 5600G (12 hilos), 30,7 GB de RAM, sin GPU (inferencia en CPU); Arch Linux, núcleo 7.3.6 |
| Casos ejecutados | CP-REN-04 (tiempo de respuesta de las consultas), CP-REN-05 (pico de memoria durante el procesamiento) |
| Resultado | **CP-REN-04 pasa** (p95 máximo 6,9 ms en reposo y 26,3 ms con un trabajo en curso, criterio ≤ 1 s); **CP-REN-05 pasa** (pico de 1,51 GB, criterio ≤ 4 GB) |

## Condiciones

- API en modo normal: uvicorn de un solo proceso en `127.0.0.1:8091`, desde `backend/` de la versión final, con
  PostgreSQL 18.7 local (puerto 5495, `alembic upgrade head` hasta `0002`), almacenamiento en una carpeta temporal
  (borrada al terminar), asistente por reglas y la tarea en segundo plano de la propia API (un trabajo a la vez).
- Modelo `prostate_mri_anatomy` 0.3.6 desde la carpeta de pesos local (no se copia).
- Cliente: script en Python con `httpx` 0.28.1 en el mismo equipo, peticiones en serie, con una cuenta de prueba de
  alias aleatorio (no se guarda). Tiempo medido en el cliente con `time.perf_counter`, de punta a punta de cada
  petición.
- p95 calculado como el valor en la posición 48 de 50 de las muestras ordenadas.

## CP-REN-04 · Tiempo de respuesta de las consultas

50 peticiones por ruta sobre el trabajo de `prostate_13` ya completado (tiempos en milisegundos):

| Ruta | Respuestas | Primera | p50 | **p95** | Máximo |
|---|---|---:|---:|---:|---:|
| `GET /api/trabajos/{id}` | 50 × 200 | 3,0 | 2,7 | **2,9** | 3,4 |
| `GET /api/estudios/{id}` | 50 × 200 | 3,7 | 2,9 | **3,0** | 3,7 |
| `GET /api/estudios` (historial con 5 estudios) | 50 × 200 | 6,4 | 4,0 | **4,3** | 6,4 |
| `GET /api/trabajos/{id}/corte/{i}` (cortes distintos, capas imagen y máscara alternadas) | 50 × 200 | 7,0 | 5,6 | **6,9** | 7,0 |
| `GET /api/trabajos/{id}/malla` | 50 × 200 | 68,3 | 2,7 | **3,4** | 68,3 |
| `POST /api/asistente` (3 preguntas de uso, con `id_trabajo`) | 50 × 200 | 5,3 | 4,0 | **5,2** | 5,4 |

- La malla tarda 68 ms la primera vez (la calcula y la guarda en la caché de la API); las siguientes salen de la caché.
- El primer corte ya encuentra el volumen en la caché, porque antes se pidió `/resultado` (como hace la interfaz).

Repetición con un trabajo **en curso** (`prostate_13` segmentándose en la tarea en segundo plano), para ver el
efecto del procesamiento sobre las consultas:

| Ruta | Respuestas | p50 | **p95** | Máximo |
|---|---|---:|---:|---:|
| `GET /api/trabajos/{id}` (el trabajo en curso) | 50 × 200 | 6,3 | **22,7** | 25,7 |
| `GET /api/trabajos/{id}/corte/{i}` | 50 × 200 | 12,4 | **26,3** | 33,3 |
| `GET /api/estudios` | 50 × 200 | 7,6 | **19,1** | 23,7 |
| `POST /api/asistente` | 50 × 200 | 9,3 | **21,8** | 26,3 |

Con la CPU ocupada por la segmentación, las consultas tardan de 3 a 7 veces más, pero siguen muy por debajo de 1 s.

## CP-REN-05 · Pico de memoria del proceso de uvicorn

`ps -o rss= -p <pid de uvicorn>` cada segundo (103 muestras) mientras se procesaron en serie los 5 casos de prueba,
empezando con el modelo sin cargar (arranque en frío):

| Momento | RSS |
|---|---:|
| Línea base (API recién arrancada, modelo sin cargar) | 459 MB |
| Pico durante `prostate_13` (incluye cargar los pesos) | 1406 MB |
| Pico durante `prostate_17` | 1467 MB |
| Pico durante `prostate_28` | 1437 MB |
| Pico durante `prostate_34` | 1466 MB |
| Pico durante `prostate_44` | **1547 MB (1,51 GB)** |
| 5 s después del último trabajo | 869 MB |

Tiempo desde «Procesar» hasta el estado final, en la misma corrida: 15,2 s, 14,1 s, 10,1 s, 12,1 s y 16,2 s.

El pico (1,51 GB) queda a 2,5 GB del límite de 4 GB. Entre trabajos la memoria vuelve a unos 870 MB (pesos y cachés
cargados) y no crece de un caso a otro más allá de la diferencia de tamaño entre volúmenes.

## Defectos

Ninguno.

## Conclusión

Frente al criterio del plan, **CP-REN-04 pasa** (todas las consultas con p95 ≤ 7 ms en reposo y ≤ 27 ms con un
trabajo en curso, frente a 1 s) y **CP-REN-05 pasa** (pico de 1,51 GB frente a 4 GB). La memoria de un procesamiento
en CPU no es un riesgo en este equipo.
