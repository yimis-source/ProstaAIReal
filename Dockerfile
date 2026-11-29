# Demostración académica de Prosta-AI en un solo contenedor (Hugging Face Spaces, SDK Docker, CPU).
# Uso académico y experimental: los resultados no son un diagnóstico. No es un despliegue de producción.
# Guía: docs/despliegue/demo_huggingface.md

# --- Etapa 1: interfaz compilada (frontend/dist) ---
FROM node:24-slim AS interfaz
WORKDIR /src/frontend
COPY frontend/package.json frontend/package-lock.json ./
RUN npm ci --no-audit --no-fund
COPY frontend/ ./
RUN npm run build

# --- Etapa 2: API (FastAPI) que también sirve la interfaz ---
FROM python:3.12-slim
COPY --from=ghcr.io/astral-sh/uv:0.13 /uv /usr/local/bin/uv

# Hugging Face ejecuta el contenedor con el usuario 1000; nada corre como root
RUN useradd --create-home --uid 1000 prosta
USER prosta
ENV HOME=/home/prosta \
    PYTHONUNBUFFERED=1 \
    UV_NO_CACHE=1 \
    UV_LINK_MODE=copy \
    UV_COMPILE_BYTECODE=1
WORKDIR /home/prosta/app

# Dependencias primero (capa que se reutiliza mientras no cambie el lock); torch sale del índice de CPU.
# --locked: si uv.lock no corresponde a pyproject.toml la construcción falla en lugar de resolver otras versiones
COPY --chown=prosta backend/pyproject.toml backend/uv.lock backend/
RUN cd backend && uv sync --locked --no-install-project
ENV VIRTUAL_ENV=/home/prosta/app/backend/.venv \
    PATH=/home/prosta/app/backend/.venv/bin:$PATH

# Código del backend y migraciones
COPY --chown=prosta backend/ backend/
RUN cd backend && uv sync --locked

# Pesos del bundle MONAI prostate_mri_anatomy (Apache 2.0), descargados al construir: no están en el repositorio
COPY --chown=prosta scripts/descargar_modelo.py scripts/arrancar_demo.sh scripts/
RUN python scripts/descargar_modelo.py --destino modelos

COPY --chown=prosta --from=interfaz /src/frontend/dist frontend/dist

ENV PROSTA_FRONTEND_DIR=/home/prosta/app/frontend/dist \
    PROSTA_MODELO_DIR=/home/prosta/app/modelos \
    PROSTA_DEMO_DATOS=/home/prosta/demo \
    PROSTA_ASISTENTE_PROVEEDOR=reglas
EXPOSE 7860
CMD ["bash", "scripts/arrancar_demo.sh"]
