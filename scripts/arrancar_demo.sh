#!/usr/bin/env bash
# Arranque de la demostración académica (tarea 1825): migraciones en SQLite y uvicorn en 0.0.0.0:7860.
# Lo usa el Dockerfile; también sirve sin contenedor (ver docs/despliegue/demo_huggingface.md).
# Los datos viven en PROSTA_DEMO_DATOS y se pierden al reiniciar: es solo una demostración.
set -euo pipefail

RAIZ="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
PYTHON="${PYTHON:-python}"
CLAVE_DESARROLLO="cambiar-esta-clave-en-desarrollo"

# El script entra en backend/ antes de llamar a alembic y uvicorn: las rutas relativas se fijan antes
absoluta() {
  if [[ "$1" == /* ]]; then printf '%s\n' "$1"; else printf '%s\n' "$PWD/$1"; fi
}
if [[ "$PYTHON" == */* ]]; then PYTHON="$(absoluta "$PYTHON")"; fi

clave="${PROSTA_SECRET_KEY:-}"
if [[ -z "$clave" || "$clave" == "$CLAVE_DESARROLLO" ]]; then
  echo "Falta PROSTA_SECRET_KEY (secreto del Space) o es la clave de desarrollo; no se arranca." >&2
  exit 1
fi
if (( ${#clave} < 32 )); then
  echo "PROSTA_SECRET_KEY debe tener al menos 32 caracteres." >&2
  exit 1
fi

DATOS="${PROSTA_DEMO_DATOS:-${TMPDIR:-/tmp}/prosta-demo}"
DATOS="$(absoluta "$DATOS")"
mkdir -p "$DATOS"
export PROSTA_DATABASE_URL="${PROSTA_DATABASE_URL:-sqlite:///$DATOS/prosta_demo.db}"
export PROSTA_STORAGE_DIR="$(absoluta "${PROSTA_STORAGE_DIR:-$DATOS/almacenamiento}")"
export PROSTA_MODELO_DIR="$(absoluta "${PROSTA_MODELO_DIR:-$RAIZ/modelos}")"
export PROSTA_FRONTEND_DIR="$(absoluta "${PROSTA_FRONTEND_DIR:-$RAIZ/frontend/dist}")"
export PROSTA_ASISTENTE_PROVEEDOR="${PROSTA_ASISTENTE_PROVEEDOR:-reglas}"
PUERTO="${PROSTA_DEMO_PUERTO:-7860}"

if [[ "$PROSTA_DATABASE_URL" != sqlite:///* ]]; then
  echo "La demostración usa SQLite (PROSTA_DATABASE_URL=sqlite:///...)." >&2
  exit 1
fi
if [[ ! -f "$PROSTA_FRONTEND_DIR/index.html" ]]; then
  echo "Aviso: no hay interfaz compilada en $PROSTA_FRONTEND_DIR; solo se sirve la API." >&2
fi

echo "Prosta-AI (demostración académica, no diagnóstico): migraciones en $PROSTA_DATABASE_URL"
cd "$RAIZ/backend"
"$PYTHON" -m alembic upgrade head

echo "Prosta-AI: escuchando en 0.0.0.0:$PUERTO"
exec "$PYTHON" -m uvicorn prosta_ai.api.app:create_app --factory --host 0.0.0.0 --port "$PUERTO"
