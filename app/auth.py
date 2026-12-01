"""Emisión y validación de tokens JWT con control de roles."""
from datetime import datetime, timedelta, timezone
from functools import wraps

import jwt
from flask import current_app, g, request

from .models import Usuario


def crear_token(usuario):
    expira = datetime.now(timezone.utc) + timedelta(minutes=current_app.config["JWT_EXPIRA_MINUTOS"])
    payload = {"sub": str(usuario.id), "rol": usuario.rol, "exp": expira}
    return jwt.encode(payload, current_app.config["SECRET_KEY"], algorithm="HS256")


def requiere_rol(*roles):
    """Decorador: valida el token y que el usuario tenga uno de los roles indicados."""

    def decorador(fn):
        @wraps(fn)
        def envoltura(*args, **kwargs):
            encabezado = request.headers.get("Authorization", "")
            if not encabezado.startswith("Bearer "):
                return {"error": "Falta el token"}, 401
            try:
                datos = jwt.decode(encabezado[7:], current_app.config["SECRET_KEY"], algorithms=["HS256"])
            except jwt.PyJWTError:
                return {"error": "Token inválido o expirado"}, 401
            if roles and datos["rol"] not in roles:
                return {"error": "No tienes permiso para esta acción"}, 403
            g.usuario = Usuario.query.get(int(datos["sub"]))
            return fn(*args, **kwargs)

        return envoltura

    return decorador
