import os
from dotenv import load_dotenv

from db import init_mongo, init_postgres
from services import (
    MongoCustomerService,
    PostgresCustomerService
)

from utils.file_utils import save_dataframe_to_assets
from utils.validator import CustomerDataValidator

load_dotenv()

mongo_conn = init_mongo(
    host=os.getenv("MONGO_HOST"),
    port=int(os.getenv("MONGO_PORT")),
    db_name=os.getenv("MONGO_DB"),
    username=os.getenv("MONGO_INITDB_ROOT_USERNAME"),
    password=os.getenv("MONGO_INITDB_ROOT_PASSWORD")
)

engine, SessionLocal = init_postgres(
    user=os.getenv("POSTGRES_USER"),
    password=os.getenv("POSTGRES_PASSWORD"),
    host=os.getenv("POSTGRES_HOST"),
    port=int(os.getenv("POSTGRES_PORT")),
    db_name=os.getenv("POSTGRES_DB")
)

session = SessionLocal()
mongo_service = MongoCustomerService()
postgres_service = PostgresCustomerService()
validator = CustomerDataValidator()


def main():
    # 4.1 counts the number of rows in the inner join of all three tables and, accordingly, the number of jsons in
    # the collection
    total_mg_shipments = mongo_service.get_total_shipments()
    total_pg_shipments = postgres_service.get_total_joined_shipments(session)

    if total_mg_shipments != total_pg_shipments:
        print(f"Shipments list length mismatch: {total_mg_shipments} vs {total_pg_shipments}")
    else:
        print(f"Shipments list length match: {total_mg_shipments}")

    # 4.2 select in postgres and find in mongodb, which have at least one condition and return the same results,
    # just in the corresponding structures
    partial_name = 'adam'
    orders_count = 2

    filtered_mg_customers = mongo_service.get_customers_by_partial_name_and_orders_count(partial_name, orders_count)
    filtered_pg_customers = postgres_service.get_customers_by_partial_name_and_orders_count(session, partial_name,
                                                                                            orders_count)
    validator.validate_customers(filtered_mg_customers, filtered_pg_customers)

    # 4.3 save the result of the select in a Pandas dataframe for further analysis
    mongo_df = mongo_service.customers_to_df(filtered_mg_customers)
    save_dataframe_to_assets(mongo_df, "mongo_df.csv")

    postgres_df = postgres_service.customers_to_df(filtered_pg_customers)
    save_dataframe_to_assets(postgres_df, "postgres_df.csv")


if __name__ == "__main__":
    main()
