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

database_url = f"postgresql+psycopg2://{POSTGRES_USER}:{POSTGRES_PASSWORD}@{POSTGRES_HOST}:{POSTGRES_PORT}/{POSTGRES_DB}"


def wait_for_postgres(timeout: int = 60):
    start_time = time.time()
    while True:
        try:
            engine = create_engine(database_url)
            with engine.connect() as conn:
                conn.close()
            print("Postgres is ready!")
            return engine
        except SQLAlchemyError as e:
            elapsed = time.time() - start_time
            if elapsed > timeout:
                print(f"Postgres not ready after {timeout} seconds. Exiting.", e)
                sys.exit(1)
            print("Waiting for Postgres to be ready...", e)
            time.sleep(2)


print("Starting seed_postgres_db.py")

with open(file_path, "r", encoding="utf-8") as f:
    raw_data = json.load(f)

customers = [CustomerModel(**c) for c in raw_data]

engine = wait_for_postgres()
Session = sessionmaker(bind=engine)
session = Session()

try:
    for c in customers:
        customer = Customer(
            customer_id=c.customer_id,
            customer_name=c.customer_name
        )
        session.add(customer)

        for o in c.orders:
            order = Order(
                order_date=datetime.strptime(o.order_date, "%Y-%m-%d").date(),
                customer=customer
            )
            session.add(order)
            session.flush()

            for s in o.shipments:
                shipment = Shipment(
                    shipment_date=datetime.strptime(s.shipment_date, "%Y-%m-%d").date(),
                    order=order
                )
                session.add(shipment)

    session.commit()
    print("Data import completed successfully!")

except Exception as e:
    session.rollback()
    print("Error during import:", e)
    raise
finally:
    session.close()
