from flask import Blueprint, request

from ..auth import crear_token
from ..models import Usuario

bp = Blueprint("auth", __name__)


@bp.post("/login")
def login():
    datos = request.get_json(silent=True) or {}
    usuario = Usuario.query.filter_by(email=datos.get("email", "")).first()
    if not usuario or not usuario.check_password(datos.get("password", "")):
        return {"error": "Credenciales incorrectas"}, 401
    return {"token": crear_token(usuario), "rol": usuario.rol}
