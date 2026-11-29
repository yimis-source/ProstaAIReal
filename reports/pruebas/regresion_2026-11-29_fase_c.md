# Regresión de los scripts de los ciclos 1 a 5 (CP-REG-02) · 29/11/2026

Fase C del Plan de Pruebas v1.2 (RD-40). Responsable: Fernando Angulo (Tester). En la fase B este caso no se
ejecutó y pasó a la fase C. Uso académico y no diagnóstico: solo MSD Task05 (público), leído en su sitio y no copiado.

| Dato | Valor |
|---|---|
| Fecha | 29/11/2026, pasada la una de la tarde |
| Versión probada | `v0.7-ciclo7` (`2e7c6b9`, el mismo código de `c51cfc6`), con el entorno nuevo de `humo_2026-11-29_fase_c.md` |
| Datos | MSD Task05 completo (32 casos con máscara y 16 sin máscara). PROMISE12 **no está** en este equipo |
| Modelo | `prostate_mri_anatomy` 0.3.6, pesos locales (no se copian) |
| Criterio del plan | Los informes regenerados coinciden con los de `reports/` |

## Resultado

| Script | Informe de referencia | Resultado |
|---|---|---|
| `scripts/control_calidad.py --datos <carpeta con Task05_Prostate>` | `reports/calidad/control_calidad.csv` (ciclo 3) | **Coincide.** 48 casos revisados, 0 excluidos. Las 48 filas de MSD Task05 son idénticas a las del ciclo 3 (la única diferencia es el fin de línea `\r\n` que escribe el módulo `csv`). Las 80 filas de PROMISE12 no se pudieron regenerar |
| `scripts/verificar_fuga.py` | `reports/division/verificacion_division.md` (ciclo 3) | **Coincide la parte 1:** división de Task05 verificada (semilla 2026, huella SHA-256 intacta, 22 / 5 / 5, sin intersecciones). **La parte 2** (pacientes compartidos con PROMISE12) no se pudo repetir sin PROMISE12. Ver D-061 |
| `scripts/verificar_roi.py --evaluacion reports/evaluacion/evaluacion_prostate_mri_anatomy_2026-11-21.csv` | `reports/roi/verificacion_roi_2026-11-11.md` | **Coincide.** 5 de 5 casos cumplen todas las comprobaciones: forma y afín iguales a la imagen, máscara binaria, cabecera sin texto y el Dice de la máscara guardada igual al del pipeline y al del informe. Informe nuevo: `reports/roi/verificacion_roi_2026-11-29.md` (de 13:01 a 13:03) |

Dice por caso (también CP-REG-03): prostate_13 0,9012 · prostate_17 0,9097 · prostate_28 0,8320 ·
prostate_34 0,9105 · prostate_44 0,9090 · **media 0,8925**, igual que en la evaluación del ciclo 5.

## Defecto encontrado

| Id | Severidad | Descripción | Corrección |
|---|---|---|---|
| D-061 | Baja | Sin los NIfTI convertidos de PROMISE12, `verificar_fuga.py` no avisaba: escribía «0 casos de MSD Task05 son exactamente el mismo estudio que un caso de PROMISE12» y en la consola «0 casos compartidos», como si hubiera comparado. El informe del ciclo 3, con los datos, sí encuentra pares compartidos. Un resultado así podía leerse como «no hay fuga» sin haber revisado nada | El script cuenta las imágenes T2 de cada conjunto y, si falta alguno, escribe «No se comparó» con las cantidades y lo dice en la consola (Fernando, `fix(scripts)`). Probado con la carpeta vacía |

## Observación (PROMISE12)

PROMISE12 no se usa en la aplicación ni en la evaluación: el ciclo 3 lo dejó solo como referencia por la fuga de
pacientes que encontró este mismo script. La comparación con PROMISE12 depende de los datos, no del código de la
versión 0.7.0, y ni los datos ni la parte del script que compara cambiaron desde el ciclo 3. Por eso CP-REG-02 se da
por **aprobado con observación**: el resultado del ciclo 3 (`reports/division/verificacion_division.md`) sigue
vigente y se repite cuando el equipo vuelva a tener PROMISE12 en un equipo.
