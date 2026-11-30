# Registro de decisiones

Reúne en un solo lugar las decisiones técnicas y de gestión del proyecto, cada una con su fecha, sus alternativas, su motivo, su evidencia en el repositorio y quién la tomó. Es parte del Entregable 8 (documentación final).

## Ficha

| Campo | Detalle |
|---|---|
| Paquete EDT | 1.5 (cierre: documentación completa) |
| Fecha y versión | Versión 1.5 del 29/11/2026; decisiones del 10/10 al 29/11/2026; tarea 1801 del ciclo 7; para RD-36 a RD-39, tareas 1809 y 1819; RD-40 a RD-42, fase C del Plan de Pruebas; RD-43, tarea 1827 |
| Autor | Juan David Riascos Erazo (Analista, Monitoreo y control; Gerente de calidad y proceso) |
| Formato | Markdown en el repositorio |

## Contenido principal

* **Total:** 43 decisiones: 19 de requisitos, datos y modelo (RD-01 a RD-19, ciclos 1 a 5) y 24 de la replanificación, la aplicación web y las pruebas (RD-20 a RD-43, ciclos 6 y 7, fase C y lo posterior). Las de la fase B: RD-37 (qué se corrigió en la 1818 y qué quedó como riesgo residual), RD-38 (demostración en Hugging Face Spaces con SQLite) y RD-39 (paridad con la versión base). Las de la fase C: RD-40 (adelantarla al 29/11 y publicar la versión 0.7.1), RD-41 (no ejecutar CP-COM-03 y aceptar D-057) y RD-42 (cerrar RU-01 con método alterno). Después de la fase C: RD-43 (integrar en la 0.7.1 el rediseño de la interfaz, el visor 3D en el volumen, con el cambio de la malla en el backend después del congelamiento RD-27, y D-062, y después el logo y los ajustes de animación, con compilación, recorrido y 407 pruebas del backend en verde).
* **Regla:** ninguna es nueva; cada fila sale de un documento, un commit, un PR o un defecto del repositorio, citado en la columna «Evidencia».
* **Ciclos 1 a 5:** acceso con alias y contraseña (DEC-01), procesamiento desde «Procesar» (DEC-02), MSD Task05 como conjunto principal, división por paciente 22 / 5 / 5, arquitectura por capas con un backend de un proceso, PROMISE12 y Prostate158 fuera de la evaluación, y el modelo preentrenado frente al ajustado.
* **Ciclos 6 y 7:** la replanificación (RD-20), el recorte con MoSCoW (RD-21), el contrato de la API antes del código (RD-22), solo NIfTI (RD-23), RF-05 en la carga (RD-24), PostgreSQL local, el congelamiento del código, el punto de decisión de lo condicionado (RD-29), la apertura de CU05 (RD-33), DICOM fuera de la versión entregada (RD-34) el cierre del ciclo 7 el 27/11, con RU-01 como riesgo residual (RD-35), y la ampliación del ciclo 7 de la noche del 28/11 (RD-36): DICOM, CU06, visor 3D, demostración y fase B de pruebas sobre la versión final. RD-36 reemplaza lo que corresponde de RD-34 y RD-35, que se conservan como se decidieron.
* **Relación:** los riesgos que dejan estas decisiones están en [Riesgos residuales](riesgos-residuales.md); el recorte, en [Replanificación de los ciclos 6 y 7](../1.4-monitoreo-y-control/replanificacion-ciclos-6-y-7.md).

## Documento original

* [Registro de decisiones (Markdown)](../carpeta-docs.md) — `docs/gestion/cierre/registro_decisiones.md`
