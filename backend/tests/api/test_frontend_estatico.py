"""La API sirve la interfaz compilada en / solo si se indica PROSTA_FRONTEND_DIR (1825)."""
import pytest
from fastapi.testclient import TestClient

from prosta_ai.api.app import create_app
from prosta_ai.config import Settings

INDEX = "<!doctype html><html><body><div id=\"root\"></div></body></html>"
SCRIPT = "console.log('interfaz');"


def _settings(tmp_path, **extra):
    return Settings(
        _env_file=None,
        database_url=f"sqlite:///{tmp_path / 'interfaz.db'}",
        storage_dir=tmp_path / "almacen",
        worker_activo=False,
        **extra,
    )


@pytest.fixture
def dist(tmp_path):
    carpeta = tmp_path / "dist"
    (carpeta / "assets").mkdir(parents=True)
    (carpeta / "index.html").write_text(INDEX, encoding="utf-8")
    (carpeta / "assets" / "app.js").write_text(SCRIPT, encoding="utf-8")
    return carpeta


@pytest.fixture
def cliente(tmp_path, dist):
    return TestClient(create_app(_settings(tmp_path, frontend_dir=dist)))


def test_raiz_sirve_index(cliente):
    r = cliente.get("/")
    assert r.status_code == 200
    assert r.text == INDEX
    assert r.headers["content-type"].startswith("text/html")


def test_ruta_de_react_devuelve_index(cliente):
    for ruta in ("/historial", "/trabajos/12/resultado"):
        r = cliente.get(ruta)
        assert r.status_code == 200, ruta
        assert r.text == INDEX


def test_archivo_estatico_se_sirve_tal_cual(cliente):
    r = cliente.get("/assets/app.js")
    assert r.status_code == 200
    assert r.text == SCRIPT


def test_archivo_inexistente_con_extension_da_404(cliente):
    # Un .js que falta no debe recibir el HTML del index
    assert cliente.get("/assets/no-existe.js").status_code == 404


def test_api_salud_sigue_siendo_la_api(cliente):
    r = cliente.get("/api/salud")
    assert r.status_code == 200
    assert r.json()["estado"] == "ok"


def test_ruta_inexistente_de_la_api_no_devuelve_la_interfaz(cliente):
    for metodo in ("get", "post"):
        r = getattr(cliente, metodo)("/api/no-existe")
        assert r.status_code == 404, metodo
        assert r.json() == {"detalle": "Recurso no encontrado."}


def test_sin_variable_no_se_monta_nada(tmp_path):
    cliente = TestClient(create_app(_settings(tmp_path)))
    assert cliente.get("/").status_code == 404
    assert cliente.get("/historial").status_code == 404
    assert cliente.get("/api/salud").status_code == 200


def test_variable_desde_el_entorno(tmp_path, dist, monkeypatch):
    monkeypatch.setenv("PROSTA_FRONTEND_DIR", str(dist))
    settings = Settings(
        _env_file=None,
        database_url=f"sqlite:///{tmp_path / 'interfaz.db'}",
        storage_dir=tmp_path / "almacen",
        worker_activo=False,
    )
    assert settings.frontend_dir == dist
    assert TestClient(create_app(settings)).get("/historial").text == INDEX


def test_carpeta_sin_index_no_se_monta(tmp_path):
    vacia = tmp_path / "vacia"
    vacia.mkdir()
    cliente = TestClient(create_app(_settings(tmp_path, frontend_dir=vacia)))
    assert cliente.get("/").status_code == 404
    assert cliente.get("/api/salud").status_code == 200
