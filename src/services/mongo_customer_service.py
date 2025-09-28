import pandas as pd

from db.models.mongo_models import Customer as MgCustomer
from .base_customer_service import BaseCustomerService


class MongoCustomerService(BaseCustomerService):

    @staticmethod
    def get_total_customers():
        return MgCustomer.objects.count()

    @classmethod
    def get_customers_by_partial_name_and_orders_count(cls, name_contains: str, orders_count: int):
        cls.validate_orders_count(orders_count)
        name_contains = cls.normalize_name(name_contains)
        return MgCustomer.objects(
            customer_name__icontains=name_contains,
            orders__size=orders_count
        )

    @staticmethod
    def get_total_shipments():
        pipeline = [
            {"$unwind": "$orders"},
            {"$unwind": "$orders.shipments"},
            {"$count": "total_shipments"}
        ]
        result = MgCustomer._get_collection().aggregate(pipeline)
        return next(result, {}).get("total_shipments", 0)

    @staticmethod
    def customers_to_df(customers):
        data = [
            {
                "customer_id": cust.customer_id,
                "customer_name": cust.customer_name,
                "order_id": order.order_id if order else None,
                "order_date": order.order_date if order else None,
                "shipment_id": shipment.shipment_id if shipment else None,
                "shipment_date": shipment.shipment_date if shipment else None
            }
            for cust in customers
            for order in (cust.orders or [None])
            for shipment in (order.shipments if order and order.shipments else [None])
        ]

        df = pd.DataFrame(data)

        for col in ["customer_id", "order_id", "shipment_id"]:
            df[col] = df[col].astype("Int64")

        for col in ["order_date", "shipment_date"]:
            df[col] = pd.to_datetime(df[col])

        return df
