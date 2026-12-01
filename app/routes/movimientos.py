from datetime import datetime

from flask import Blueprint, g, request

from ..auth import requiere_rol
from ..extensions import db
from ..models import Movimiento, Producto

bp = Blueprint("movimientos", __name__)


@bp.post("")
@requiere_rol("administrador", "almacenista")
def registrar():
    datos = request.get_json(silent=True) or {}
    tipo = datos.get("tipo")
    cantidad = datos.get("cantidad")
    if tipo not in ("entrada", "salida") or not isinstance(cantidad, int) or cantidad <= 0:
        return {"error": "tipo debe ser entrada o salida y cantidad un entero positivo"}, 400

    # Bloqueo de fila: evita stock negativo cuando llegan dos salidas al mismo tiempo
    producto = (
        db.session.query(Producto)
        .filter_by(id=datos.get("producto_id"))
        .with_for_update()
        .first()
    )
    if producto is None:
        return {"error": "Producto no encontrado"}, 404
    if tipo == "salida" and producto.stock < cantidad:
        db.session.rollback()
        return {"error": f"Stock insuficiente: hay {producto.stock}"}, 409

    producto.stock += cantidad if tipo == "entrada" else -cantidad
    movimiento = Movimiento(producto_id=producto.id, usuario_id=g.usuario.id, tipo=tipo, cantidad=cantidad)
    db.session.add(movimiento)
    db.session.commit()
    return movimiento.to_dict(), 201


@bp.get("")
@requiere_rol("administrador", "almacenista")
def historial():
    consulta = Movimiento.query
    if desde := request.args.get("desde"):
        consulta = consulta.filter(Movimiento.fecha >= datetime.fromisoformat(desde))
    if hasta := request.args.get("hasta"):
        consulta = consulta.filter(Movimiento.fecha <= datetime.fromisoformat(hasta))
    movimientos = consulta.order_by(Movimiento.fecha.desc()).limit(200).all()
    return {"movimientos": [m.to_dict() for m in movimientos]}
