import json
import os
import random
from datetime import datetime, timedelta

from faker import Faker

fake = Faker()

id_first_level = 1
id_second_level = 1
id_third_level = 1

start_of_year = datetime(datetime.today().year - 5, 1, 1)
today = datetime.today()

customers = []

for _ in range(20000):
    customer_id = id_first_level
    id_first_level += 1

    customer = {
        "customer_id": customer_id,
        "customer_name": fake.name(),
        "orders": []
    }

    num_orders = random.randint(0, 9)

    if num_orders > 0:
        delta_days = (today - start_of_year).days
        step = delta_days // num_orders
    else:
        step = 0

    for i in range(num_orders):
        order_date = start_of_year + timedelta(days=step * i)
        order = {
            "order_id": id_second_level,
            "order_date": order_date.strftime("%Y-%m-%d"),
            "shipments": []
        }
        id_second_level += 1

        num_shipments = random.randint(0, 3)
        current_shipment_date = order_date
        for j in range(num_shipments):
            delta = timedelta(days=random.randint(1, 3))
            current_shipment_date += delta

            if current_shipment_date > today:
                shipment_date_str = today.strftime("%Y-%m-%d")
            else:
                shipment_date_str = current_shipment_date.strftime("%Y-%m-%d")

            shipment = {
                "shipment_id": id_third_level,
                "shipment_date": shipment_date_str
            }
            id_third_level += 1
            order["shipments"].append(shipment)

        customer["orders"].append(order)

    customers.append(customer)

base_dir = os.path.dirname(os.path.dirname(__file__))
file_path = os.path.join(base_dir, "assets", "customers.json")

with open(file_path, "w", encoding="utf-8") as f:
    json.dump(customers, f, ensure_ascii=False, indent=2)

print("Data saved to customers.json")
