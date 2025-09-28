import os
import sys
import time
import json
from datetime import datetime

from sqlalchemy.engine.create import create_engine
from sqlalchemy.orm.session import sessionmaker
from sqlalchemy.exc import SQLAlchemyError

from db.models.postgres_models import Customer, Order, Shipment
from schema.schemas import CustomerModel

file_path = os.getenv(
    "CUSTOMERS_FILE",
    os.path.join(os.path.dirname(__file__), "../../assets/customers.json")
)

POSTGRES_USER = os.getenv("POSTGRES_USER", "root")
POSTGRES_PASSWORD = os.getenv("POSTGRES_PASSWORD", "pass")
POSTGRES_HOST = os.getenv("POSTGRES_HOST", "localhost")
POSTGRES_PORT = os.getenv("POSTGRES_PORT", "5432")
POSTGRES_DB = os.getenv("POSTGRES_DB", "mydb")

database_url = (
    f"postgresql+psycopg2://{POSTGRES_USER}:{POSTGRES_PASSWORD}@{POSTGRES_HOST}:{POSTGRES_PORT}/{POSTGRES_DB}"
)

timeout = 60
start_time = time.time()

while True:
    try:
        engine = create_engine(database_url)
        conn = engine.connect()
        conn.close()
        print("Postgres is ready!")
        break
    except SQLAlchemyError as e:
        elapsed = time.time() - start_time
        if elapsed > timeout:
            print(f"Postgres not ready after {timeout} seconds. Exiting.", e)
            sys.exit(1)
        print("Waiting for Postgres to be ready...", e)
        time.sleep(2)

engine = create_engine(database_url)
Session = sessionmaker(bind=engine)
session = Session()

print("Starting seed_postgres_db.py")

with open(file_path, "r") as f:
    raw_data = json.load(f)

customers = [CustomerModel(**c) for c in raw_data]

customer_objs = []
order_objs = []
shipment_objs = []

for c in customers:
    customer_objs.append(
        Customer(customer_id=c.customer_id, customer_name=c.customer_name)
    )

    for o in c.orders:
        order_objs.append(
            Order(
                order_id=o.order_id,
                order_date=datetime.strptime(o.order_date, "%Y-%m-%d").date(),
                customer_id=c.customer_id
            )
        )

        for s in o.shipments:
            shipment_objs.append(
                Shipment(
                    shipment_id=s.shipment_id,
                    shipment_date=datetime.strptime(s.shipment_date, "%Y-%m-%d").date(),
                    order_id=o.order_id
                )
            )


BATCH_SIZE = 3000

def bulk_save(data):
    for i in range(0, len(data), BATCH_SIZE):
        chunk = data[i:i+BATCH_SIZE]
        session.bulk_save_objects(chunk)
        session.commit()
        print(f"Inserted {i + len(chunk)} objects")

bulk_save(customer_objs)
bulk_save(order_objs)
bulk_save(shipment_objs)

session.close()
print("Data import completed successfully!")
