from typing import List

from pydantic import BaseModel


class ShipmentModel(BaseModel):
    shipment_id: int
    shipment_date: str

class OrderModel(BaseModel):
    order_id: int
    order_date: str
    shipments: List[ShipmentModel] = []

class CustomerModel(BaseModel):
    customer_id: int
    customer_name: str
    orders: List[OrderModel] = []
