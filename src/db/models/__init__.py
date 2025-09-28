from .mongo_models import Customer as MgCustomer
from .postgres_models import Customer as PgCustomer, Order as PgOrder, Shipment as PgShipment

__all__ = [
    "MgCustomer",
    "PgCustomer",
    "PgOrder",
    "PgShipment"
]
