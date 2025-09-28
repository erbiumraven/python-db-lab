import pandas as pd

from sqlalchemy.orm import joinedload
from sqlalchemy.sql.functions import func
from db.models.postgres_models import Customer as PgCustomer, Order as PgOrder, Shipment as PgShipment
from .base_customer_service import BaseCustomerService


class PostgresCustomerService(BaseCustomerService):

    @staticmethod
    def get_total_customers(session):
        return session.query(PgCustomer).count()

    @classmethod
    def get_customers_by_partial_name_and_orders_count(cls, session, name_contains: str, orders_count: int):
        cls.validate_orders_count(orders_count)
        name_contains = cls.normalize_name(name_contains)

        subq = (
            session.query(
                PgCustomer.customer_id,
                func.count(PgOrder.order_id).label("orders_count")
            )
            .join(PgOrder)
            .group_by(PgCustomer.customer_id)
            .subquery()
        )

        query = (
            session.query(PgCustomer)
            .join(subq, PgCustomer.customer_id == subq.c.customer_id)
            .filter(subq.c.orders_count == orders_count)
            .filter(PgCustomer.customer_name.ilike(f"%{name_contains}%"))
            .options(joinedload(PgCustomer.orders).joinedload(PgOrder.shipments))
        )

        return query.all()

    @staticmethod
    def get_total_joined_shipments(session):
        return (
            session.query(func.count(PgShipment.shipment_id))
            .join(PgCustomer.orders)
            .join(PgOrder.shipments)
            .scalar()
        )

    @staticmethod
    def customers_to_df(customers):
        data = []

        for cust in customers:
            if not cust.orders:
                data.append({
                    "customer_id": cust.customer_id,
                    "customer_name": cust.customer_name,
                    "order_id": None,
                    "order_date": None,
                    "shipment_id": None,
                    "shipment_date": None
                })
            else:
                for order in cust.orders:
                    if not order.shipments:
                        data.append({
                            "customer_id": cust.customer_id,
                            "customer_name": cust.customer_name,
                            "order_id": order.order_id,
                            "order_date": order.order_date,
                            "shipment_id": None,
                            "shipment_date": None
                        })
                    else:
                        for shipment in order.shipments:
                            data.append({
                                "customer_id": cust.customer_id,
                                "customer_name": cust.customer_name,
                                "order_id": order.order_id,
                                "order_date": order.order_date,
                                "shipment_id": shipment.shipment_id,
                                "shipment_date": shipment.shipment_date
                            })

        df = pd.DataFrame(data)

        int_cols = ["customer_id", "order_id", "shipment_id"]
        for col in int_cols:
            df[col] = df[col].astype("Int64")

        date_cols = ["order_date", "shipment_date"]
        for col in date_cols:
            df[col] = pd.to_datetime(df[col])

        return df