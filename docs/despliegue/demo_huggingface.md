# Demostración en Hugging Face Spaces (tarea 1825)

Responsable: Yimis Buenaventura (Líder). Ciclo 7.

> **Uso académico y experimental. Los resultados no son un diagnóstico, no sustituyen la evaluación de un
> profesional de la salud y la aplicación no es un dispositivo médico.**

Esta guía publica Prosta-AI como **demostración académica** en un Space de Hugging Face (SDK Docker, CPU
gratuita). No es un despliegue de producción: el plan de alcance deja fuera la producción con alta
disponibilidad, el soporte y el mantenimiento (Won't, Acta 3.1.2; `docs/ejecucion/01_requisitos.md`).

> **Estado (30/11/2026):** el Space no se creó, porque Hugging Face ya pide la suscripción PRO para los Spaces con
> Docker. La demostración se publicó con el mismo `Dockerfile` en Azure Container Apps: <https://prosta-ai.kindsmoke-07c196e5.canadacentral.azurecontainerapps.io>.

## Qué hay en el contenedor

Un solo contenedor (`Dockerfile` en la raíz):

| Pieza | Cómo |
|---|---|
| Interfaz | Se compila en la primera etapa (Node 24, `npm ci && npm run build`) y FastAPI la sirve en `/` (`PROSTA_FRONTEND_DIR`). Una ruta de React que se recarga en el navegador recibe `index.html` |
| API | FastAPI con uvicorn en `0.0.0.0:7860`, bajo `/api`. La interfaz y la API comparten origen, así que no hace falta CORS |
| Dependencias | Python 3.12 slim con `uv sync --locked`: las versiones exactas de `backend/uv.lock`, con PyTorch de CPU |
| Pesos | `scripts/descargar_modelo.py` baja el bundle MONAI `prostate_mri_anatomy` (Apache 2.0, revisión fija) al construir. Los pesos no están en el repositorio |
| Base de datos | SQLite dentro del contenedor (`$PROSTA_DEMO_DATOS/prosta_demo.db`). `scripts/arrancar_demo.sh` aplica `alembic upgrade head` en cada arranque |
| Archivos subidos y resultados | `$PROSTA_DEMO_DATOS/almacenamiento`, en el disco del contenedor |
| Asistente (CU06) | Por reglas (`PROSTA_ASISTENTE_PROVEEDOR=reglas`): no llama a ningún servicio externo |
| Usuario | `prosta` (uid 1000), sin privilegios de root |

## 1. Crear el Space

1. En Hugging Face: **New Space**. Nombre, por ejemplo, `prosta-ai-demo`; licencia Apache 2.0; **SDK: Docker**
   (plantilla en blanco); hardware **CPU basic** (gratuito). Se recomienda **privado** mientras el equipo lo revisa.
2. Hugging Face crea el repositorio del Space con un `README.md` cuya cabecera YAML le dice cómo construir. Debe
   quedar así (el puerto 7860 es el que usa el `Dockerfile`):

   ```yaml
   ---
   title: Prosta-AI demo
   sdk: docker
   app_port: 7860
   pinned: false
   ---
   ```

   Debajo de la cabecera, copie el aviso de uso académico de esta guía.

## 2. Variables y secretos

En **Settings → Variables and secrets** del Space:

| Nombre | Tipo | Valor |
|---|---|---|
| `PROSTA_SECRET_KEY` | **Secret** | Clave aleatoria de 32 caracteres o más. Generarla con `python -c "import secrets; print(secrets.token_urlsafe(48))"`. Nunca en el repositorio ni en una variable pública |
| `PROSTA_TOKEN_HORAS` | Variable (opcional) | Horas de validez del token de acceso; por defecto 8 |

`scripts/arrancar_demo.sh` **no arranca** si falta `PROSTA_SECRET_KEY`, si es la clave de desarrollo
(`cambiar-esta-clave-en-desarrollo`) o si tiene menos de 32 caracteres. Si cambia el secreto, los tokens emitidos
dejan de valer y hay que volver a ingresar.

El resto ya viene en el `Dockerfile` y no hace falta tocarlo: `PROSTA_FRONTEND_DIR`, `PROSTA_MODELO_DIR`,
`PROSTA_DEMO_DATOS` y `PROSTA_ASISTENTE_PROVEEDOR`.

## 3. Primera construcción

El Space se construye con lo que haya en su repositorio. Desde un clon de Prosta-AI, en la versión que se quiera
mostrar, se copian solo las carpetas que usa el `Dockerfile` (así no se pisa el `README.md` del Space):

```bash
git clone https://huggingface.co/spaces/<usuario>/prosta-ai-demo ../prosta-ai-demo
git archive HEAD Dockerfile .dockerignore backend frontend scripts | tar -x -C ../prosta-ai-demo
cd ../prosta-ai-demo
git add -A && git commit -m "Prosta-AI: demostración académica" && git push
```

Para subir con `git push` se usa un token de acceso de Hugging Face con permiso de escritura (como contraseña).
Antes del `git add`, revise con `git status` que no aparezca ningún archivo de imagen médica (`*.nii`, `*.nii.gz`,
`*.dcm`, `*.zip`) ni de pesos (`*.pt`): `git archive` solo copia lo versionado, así que no deberían estar.

Tiempo aproximado de la primera construcción: **entre 6 y 12 minutos** (estimación; en el equipo no hay Docker
para medirla). Lo que más tarda es instalar PyTorch de CPU y el resto de dependencias (unos 1,3 GB en el entorno)
y descargar los pesos (unos 146 MB). Las construcciones siguientes reutilizan las capas que no cambian. El
progreso se ve en la pestaña **Logs** (Build y luego Container); al terminar, el registro muestra
`Prosta-AI: escuchando en 0.0.0.0:7860` y el Space pasa a **Running**.

Si la construcción falla en `uv sync --locked` con «The lockfile needs to be updated», alguien cambió
`backend/pyproject.toml` sin regenerar el lock: en `backend/`, `uv lock`, commit del `uv.lock` y volver a copiar.

## 4. Uso

1. Abrir la dirección del Space (`https://<usuario>-prosta-ai-demo.hf.space`).
2. **Acceso:** escribir un alias y una contraseña de 8 caracteres o más; la primera vez se crea la cuenta.
3. **Cargar:** un NIfTI (`.nii` o `.nii.gz`) o una serie DICOM en `.zip`, y si se quiere la máscara de referencia
   para ver Dice e IoU. Use solo los casos públicos del proyecto (MSD Task05_Prostate, CC BY-SA 4.0), por
   ejemplo `imagesTr/prostate_13.nii.gz` con `labelsTr/prostate_13.nii.gz`.
4. **Procesar** y seguir las cinco etapas en la pantalla de estado.
5. **ROI:** cortes con la máscara, visor 3D, métricas si hubo referencia y el aviso de uso académico.
6. El asistente de orientación responde dudas sobre el uso de la aplicación.

La comprobación del servicio es `GET /api/salud` (`{"estado": "ok", ...}`).

## 5. Límites

- **Se duerme.** En CPU gratuita, Hugging Face suspende el Space tras unas 48 horas sin visitas; la siguiente visita lo
  despierta y tarda alrededor de un minuto en responder.
- **Disco efímero.** Cada reinicio, nueva construcción o suspensión borra la base SQLite, las cuentas, los estudios
  y los resultados. Es lo esperado en una demostración: no guarde nada que quiera conservar.
- **CPU lenta.** El procesamiento corre en CPU y de uno en uno. En un portátil de 12 hilos, `prostate_13` tardó
  unos 13 s (11,6 s de segmentación); en la CPU básica del Space (2 vCPU) tarda varias veces más. Si dos personas
  procesan a la vez, el segundo trabajo espera en `pendiente`.
- **Solo datos públicos de prueba.** No cargue estudios de personas ni datos propios: el Space está en servidores
  de terceros y no tiene las garantías de la Ley 1581 de 2012. La aplicación borra los metadatos de texto del
  NIfTI y convierte el DICOM sin sus tags, pero eso no autoriza a subir datos reales.
- **Aviso de uso no diagnóstico.** La interfaz y el resultado lo muestran siempre; no lo quite de la cabecera
  del Space.
- **No es producción.** Sin copias de seguridad, sin alta disponibilidad, sin monitoreo y sin soporte. Un Space
  público es accesible para cualquiera con el enlace: el acceso por alias no es un control de usuarios.

## 6. Probarlo en local sin Docker

Los mismos pasos del `Dockerfile`, desde la raíz del repositorio (Python 3.12, Node 20 o superior, `uv`):

```bash
(cd frontend && npm ci && npm run build)                 # interfaz en frontend/dist
(cd backend && uv sync --locked)                         # entorno con las versiones de uv.lock
backend/.venv/bin/python scripts/descargar_modelo.py     # pesos en modelos/ (no se versionan)

PYTHON=backend/.venv/bin/python \
PROSTA_SECRET_KEY="$(python3 -c 'import secrets; print(secrets.token_urlsafe(48))')" \
PROSTA_DEMO_DATOS=/tmp/prosta-demo \
scripts/arrancar_demo.sh
```

Abrir `http://localhost:7860`. Si los pesos ya están en otra carpeta, se indica con
`PROSTA_MODELO_DIR=/ruta/a/modelos` (la que contiene `prostate_mri_anatomy/`). Con `PROSTA_DEMO_PUERTO` se
cambia el puerto. Para borrar la demostración basta con detener el proceso y eliminar `PROSTA_DEMO_DATOS`.

Comprobación hecha el 29/11 (sin contenedor, con las ramas de la versión combinadas): `/` y una ruta de React
devuelven la interfaz, `/api/salud` y un `/api/...` inexistente responden en JSON, y una cuenta nueva cargó
`prostate_13` con su máscara, lo procesó (Dice 0,901, IoU 0,820) y pidió el resultado, los cortes, la malla 3D y
una respuesta del asistente por la misma dirección.
