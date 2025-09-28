from .clients.mongo_client import init_mongo
from .clients.postgres_client import init_postgres
from .models.mongo_models import Customer as MgCustomer
from .models.postgres_models import Customer as PgCustomer, Order as PgOrder, Shipment as PgShipment

__all__ = [
    "init_mongo",
    "init_postgres",
    "MgCustomer",
    "PgCustomer",
    "PgOrder",
    "PgShipment",
]
