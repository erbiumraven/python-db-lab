from datetime import datetime, date
from typing import List, Any

from db import MgCustomer, PgCustomer


class CustomerDataValidator:
    """
    Validator for comparing customer data between MongoDB and Postgres.
    Checks customers, their orders, and shipments, including date normalization.
    """

    @staticmethod
    def validate_customers(
            mongo_customers: List[MgCustomer],
            postgres_customers: List[PgCustomer]
    ) -> None:
        """
        Compare lists of customers from Mongo and Postgres.
        Prints mismatches in names, orders, shipments, and dates.
        """
        if len(mongo_customers) != len(postgres_customers):
            print(
                f"Customer list length mismatch: "
                f"Mongo has {len(mongo_customers)}, Postgres has {len(postgres_customers)}"
            )

        for mg_customer in mongo_customers:
            pg_customer = next(
                (c for c in postgres_customers if c.customer_id == mg_customer.customer_id),
                None
            )
            if not pg_customer:
                print(f"Customer {mg_customer.customer_id} missing in Postgres")
                continue

            if mg_customer.customer_name != pg_customer.customer_name:
                print(
                    f"Customer name mismatch for ID {mg_customer.customer_id}: "
                    f"Mongo='{mg_customer.customer_name}', Postgres='{pg_customer.customer_name}'"
                )

            CustomerDataValidator.validate_orders(mg_customer.orders, pg_customer.orders, mg_customer.customer_id)

    @staticmethod
    def validate_orders(mongo_orders, pg_orders, customer_id: int) -> None:
        """
        Compare orders for a given customer.
        Checks order IDs and order dates, then validates shipments.
        """
        for mg_order in mongo_orders:
            pg_order = next((o for o in pg_orders if o.order_id == mg_order.order_id), None)
            if not pg_order:
                print(f"Order {mg_order.order_id} missing in Postgres (customer {customer_id})")
                continue

            if not CustomerDataValidator.compare_dates(mg_order.order_date, pg_order.order_date):
                print(
                    f"Order date mismatch for order {mg_order.order_id} (customer {customer_id}): "
                    f"Mongo={mg_order.order_date}, Postgres={pg_order.order_date}"
                )

            CustomerDataValidator.validate_shipments(mg_order.shipments, pg_order.shipments, mg_order.order_id)

    @staticmethod
    def validate_shipments(mg_shipments, pg_shipments, order_id: int) -> None:
        """
        Compare shipments for a given order.
        Checks shipment IDs and shipment dates.
        """
        for mongo_ship in mg_shipments:
            pg_ship = next((s for s in pg_shipments if s.shipment_id == mongo_ship.shipment_id), None)
            if not pg_ship:
                print(f"Shipment {mongo_ship.shipment_id} missing in Postgres (order {order_id})")
                continue

            if not CustomerDataValidator.compare_dates(mongo_ship.shipment_date, pg_ship.shipment_date):
                print(
                    f"Shipment date mismatch for shipment {mongo_ship.shipment_id} (order {order_id}): "
                    f"Mongo={mongo_ship.shipment_date}, Postgres={pg_ship.shipment_date}"
                )

    @staticmethod
    def compare_dates(mongo_date, postgres_date) -> bool:
        """
        Normalize and compare dates from MongoDB and Postgres.
        Supports datetime, date, and ISO-formatted strings.
        """

        def normalize(value):
            if isinstance(value, datetime):
                return value.date()
            if isinstance(value, date):
                return value
            if isinstance(value, str):
                try:
                    return datetime.fromisoformat(value).date()
                except ValueError:
                    return value
            return value

        return normalize(mongo_date) == normalize(postgres_date)
