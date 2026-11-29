"""Escenarios de Locust de la fase C del Plan de Pruebas (CP-CAR-03, CP-EST-01 y CP-EST-03).

Heredan las dos clases de `locustfile.py` sin cambiarlas. Uso académico y no diagnóstico.

- CAR03: 1 UsuarioProcesa y 10 UsuarioNavega (fixed_count).
- EST01: rampa de UsuarioProcesa de 5, 10, 15 y 20 usuarios, 3 min por escalón.
- EST03: 3 UsuarioProcesa y 3 UsuarioNavega (para detener PostgreSQL con usuarios activos).
Se elige con PROSTA_FASE_C=CAR03|EST01|EST03. Ejemplo (desde la raíz del repositorio):
    PROSTA_FASE_C=CAR03 .venv-carga/bin/locust -f tests/carga/escenarios_fase_c.py --headless -u 11 -r 1 \
      --run-time 10m --stop-timeout 300 --host http://localhost:8091 --csv <carpeta>/cp-car-03 --csv-full-history
"""
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from locust import LoadTestShape  # noqa: E402
from locustfile import UsuarioNavega, UsuarioProcesa  # noqa: E402,F401

MODO = os.environ.get("PROSTA_FASE_C", "CAR03")

if MODO == "CAR03":
    class Procesa(UsuarioProcesa):
        fixed_count = 1

    class Navega(UsuarioNavega):
        fixed_count = 10

    del UsuarioProcesa, UsuarioNavega

elif MODO == "EST01":
    del UsuarioNavega

    class Rampa(LoadTestShape):
        escalones = [(180, 5), (360, 10), (540, 15), (720, 20)]

        def tick(self):
            t = self.get_run_time()
            for fin, usuarios in self.escalones:
                if t < fin:
                    return usuarios, 5
            return None

elif MODO == "EST03":
    class Procesa(UsuarioProcesa):
        fixed_count = 3

    class Navega(UsuarioNavega):
        fixed_count = 3

    del UsuarioProcesa, UsuarioNavega
