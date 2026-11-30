# Demostración

Cómo se levanta Prosta-AI como demostración académica en un solo contenedor y cómo se publica en un Space de Hugging Face. No es un despliegue de producción.

> **Uso académico y experimental.** Los resultados no son un diagnóstico, no sustituyen la evaluación de un profesional de la salud y la aplicación no es un dispositivo médico.

## Ficha

| Campo | Detalle |
|---|---|
| Paquete EDT | 1.3.3 (construcción: desarrollo web e integración) |
| Fecha y versión | 29/11/2026; versión 0.7.0; tarea 1825 del ciclo 7 ampliado (RD-36) |
| Responsable | Yimis Buenaventura (Líder) |
| Formato | Markdown en el repositorio, con el `Dockerfile` y el script de arranque |

## Contenido principal

* **Un solo contenedor:** la interfaz se compila con `npm ci && npm run build` y la sirve FastAPI en `/`; la API va bajo `/api` en el puerto 7860, con las versiones exactas de `backend/uv.lock` y PyTorch de CPU.
* **Datos:** SQLite dentro del contenedor, con las migraciones aplicadas en cada arranque; los archivos subidos y los resultados van al disco del contenedor y se pierden al reiniciar. Solo se deben usar casos públicos de prueba.
* **Pesos:** se descargan al construir (`scripts/descargar_modelo.py`); no están en el repositorio.
* **Asistente:** por reglas, sin llamar a ningún servicio externo.
* **Clave:** `scripts/arrancar_demo.sh` no arranca sin una `PROSTA_SECRET_KEY` propia de 32 caracteres o más; en el Space va como secreto. La prueba de seguridad CP-SEG-11 lo comprobó con una clave vacía, con la de desarrollo y con una corta.
* **Space:** SDK Docker, CPU gratuita y, mientras el equipo lo revisa, **privado**. El Space no se creó porque Hugging Face ya pide PRO para los Spaces con Docker; la demostración quedó publicada en Azure Container Apps (https://prosta-ai.kindsmoke-07c196e5.canadacentral.azurecontainerapps.io).
* **Sin Docker:** la misma demostración se puede levantar en local con los pasos del `Dockerfile`; así se hicieron el humo y la regresión de la fase B (ver [Pruebas de la fase B](pruebas-fase-b.md)).
* **Límites:** CPU lenta, un trabajo a la vez, disco efímero, sin copias de seguridad ni monitoreo; los riesgos de seguridad que quedan para la demostración están en [Riesgos residuales](../1.5-cierre/riesgos-residuales.md).

## Documento original

* [Guía de la demostración en Hugging Face Spaces (Markdown)](../carpeta-docs.md) — `docs/despliegue/demo_huggingface.md`
* [Contenedor y arranque](../carpeta-docs.md) — `Dockerfile` y `scripts/arrancar_demo.sh`
* [Instalación, con la demostración en un solo proceso (Markdown)](../carpeta-docs.md) — `documentacion-tecnica/instalacion.md`
