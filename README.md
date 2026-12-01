# StockAPI

API REST para controlar el inventario de un almacén: productos, entradas, salidas, alertas de stock bajo y roles de usuario. Proyecto académico de la materia Taller de Bases de Datos (ITESI, 2026), desarrollado en equipo de 4; yo fui responsable del backend.

![Documentación de StockAPI](docs/captura.webp)

## Problema que resuelve

El almacén de prácticas registraba los movimientos en una hoja de cálculo compartida: había registros duplicados, no se sabía quién había movido qué y el stock real casi nunca coincidía con el registrado.

## Tecnologías

- Python 3.11 · Flask · Flask-SQLAlchemy
- PostgreSQL (SQLite en pruebas)
- PyJWT para autenticación con roles
- pytest
- OpenAPI 3 ([docs/openapi.yaml](docs/openapi.yaml))

## Arquitectura

```
app/
├── routes/        # Blueprints: auth, productos, movimientos (validan y responden)
├── auth.py        # Emisión de JWT y decorador requiere_rol()
├── models.py      # Usuario, Categoria, Producto, Movimiento
├── config.py
└── extensions.py
tests/             # Pruebas con pytest
docs/openapi.yaml  # Especificación de la API
```

## Instalación

```bash
python -m venv venv
venv\Scripts\activate        # En Linux/macOS: source venv/bin/activate
pip install -r requirements.txt
set DATABASE_URL=postgresql://usuario:clave@localhost:5432/stockapi
python run.py
```

Pruebas:

```bash
pytest
```

## Endpoints principales

| Método | Ruta | Rol |
|---|---|---|
| POST | `/api/v1/auth/login` | Público |
| GET | `/api/v1/productos` | Administrador, almacenista |
| POST / PUT / DELETE | `/api/v1/productos` | Administrador |
| POST | `/api/v1/movimientos` | Administrador, almacenista |
| GET | `/api/v1/movimientos?desde=&hasta=` | Administrador, almacenista |

## Retos técnicos

- **Stock negativo por peticiones simultáneas:** las salidas usan una transacción con bloqueo de fila (`SELECT … FOR UPDATE`).
- **Permisos por rol:** el decorador `requiere_rol()` valida el token y el rol antes de ejecutar cada ruta.
- **Reportes lentos:** índice compuesto en `movimientos(producto_id, fecha)`.

## Autor

Carlos Muñiz · [Portafolio](https://munix248-gif.github.io/portafolio/)
