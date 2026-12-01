from flask import Blueprint, request

from ..auth import requiere_rol
from ..extensions import db
from ..models import Producto

bp = Blueprint("productos", __name__)


@bp.get("")
@requiere_rol("administrador", "almacenista")
def listar():
    consulta = Producto.query
    if request.args.get("stock_bajo") == "true":
        consulta = consulta.filter(Producto.stock <= Producto.stock_minimo)
    pagina = request.args.get("pagina", 1, type=int)
    resultado = consulta.order_by(Producto.nombre).paginate(page=pagina, per_page=20, error_out=False)
    return {"productos": [p.to_dict() for p in resultado.items], "total": resultado.total}


@bp.get("/<int:producto_id>")
@requiere_rol("administrador", "almacenista")
def obtener(producto_id):
    return db.get_or_404(Producto, producto_id).to_dict()


@bp.post("")
@requiere_rol("administrador")
def crear():
    datos = request.get_json(silent=True) or {}
    if not datos.get("sku") or not datos.get("nombre"):
        return {"error": "sku y nombre son obligatorios"}, 400
    if Producto.query.filter_by(sku=datos["sku"]).first():
        return {"error": "Ya existe un producto con ese SKU"}, 409
    producto = Producto(
        sku=datos["sku"],
        nombre=datos["nombre"],
        categoria_id=datos.get("categoria_id"),
        stock_minimo=datos.get("stock_minimo", 5),
    )
    db.session.add(producto)
    db.session.commit()
    return producto.to_dict(), 201


@bp.put("/<int:producto_id>")
@requiere_rol("administrador")
def actualizar(producto_id):
    producto = db.get_or_404(Producto, producto_id)
    datos = request.get_json(silent=True) or {}
    for campo in ("nombre", "categoria_id", "stock_minimo"):
        if campo in datos:
            setattr(producto, campo, datos[campo])
    db.session.commit()
    return producto.to_dict()


@bp.delete("/<int:producto_id>")
@requiere_rol("administrador")
def eliminar(producto_id):
    producto = db.get_or_404(Producto, producto_id)
    db.session.delete(producto)
    db.session.commit()
    return "", 204
