"""Fábrica de la aplicación StockAPI."""
from flask import Flask

from .config import Config
from .extensions import db


def create_app(config_class=Config):
    app = Flask(__name__)
    app.config.from_object(config_class)

    db.init_app(app)

    from .routes.auth import bp as auth_bp
    from .routes.productos import bp as productos_bp
    from .routes.movimientos import bp as movimientos_bp

    app.register_blueprint(auth_bp, url_prefix="/api/v1/auth")
    app.register_blueprint(productos_bp, url_prefix="/api/v1/productos")
    app.register_blueprint(movimientos_bp, url_prefix="/api/v1/movimientos")

    @app.get("/api/v1/salud")
    def salud():
        return {"estado": "ok"}

    with app.app_context():
        db.create_all()

    return app
