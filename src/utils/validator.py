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
        Checks order dates, then validates shipments.
        """
        for mg_order in mongo_orders:
            pg_order = next(
                (o for o in pg_orders if CustomerDataValidator.compare_dates(o.order_date, mg_order.order_date)),
                None
            )
            if not pg_order:
                print(f"Order with date {mg_order.order_date} missing in Postgres (customer {customer_id})")
                continue

            CustomerDataValidator.validate_shipments(
                mg_order.shipments, pg_order.shipments, pg_order.order_id
            )

    @staticmethod
    def validate_shipments(mg_shipments, pg_shipments, order_id: int) -> None:
        """
        Compare shipments for a given order.
        Checks shipment dates.
        """
        for mg_ship in mg_shipments:
            pg_ship = next(
                (s for s in pg_shipments if
                 CustomerDataValidator.compare_dates(s.shipment_date, mg_ship.shipment_date)),
                None
            )

            if not pg_ship:
                print(f"Shipment with date {mg_ship.shipment_date} missing in Postgres (order {order_id})")
                continue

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
