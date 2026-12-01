import pytest

from app import create_app
from app.config import TestConfig
from app.extensions import db
from app.models import Usuario


@pytest.fixture
def cliente():
    app = create_app(TestConfig)
    with app.app_context():
        admin = Usuario(email="admin@stockapi.test", rol="administrador")
        admin.set_password("secreto123")
        db.session.add(admin)
        db.session.commit()
        yield app.test_client()


def token(cliente):
    r = cliente.post("/api/v1/auth/login", json={"email": "admin@stockapi.test", "password": "secreto123"})
    return {"Authorization": f"Bearer {r.get_json()['token']}"}


def test_sin_token_responde_401(cliente):
    assert cliente.get("/api/v1/productos").status_code == 401


def test_crear_producto_y_registrar_movimientos(cliente):
    h = token(cliente)
    r = cliente.post("/api/v1/productos", json={"sku": "CUA-100", "nombre": "Cuaderno"}, headers=h)
    assert r.status_code == 201
    pid = r.get_json()["id"]

    r = cliente.post("/api/v1/movimientos", json={"producto_id": pid, "tipo": "entrada", "cantidad": 10}, headers=h)
    assert r.status_code == 201

    r = cliente.post("/api/v1/movimientos", json={"producto_id": pid, "tipo": "salida", "cantidad": 15}, headers=h)
    assert r.status_code == 409  # no permite stock negativo

    assert cliente.get(f"/api/v1/productos/{pid}", headers=h).get_json()["stock"] == 10
