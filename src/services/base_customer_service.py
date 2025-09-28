class BaseCustomerService:

    @staticmethod
    def validate_orders_count(orders_count: int):
        if orders_count < 0:
            raise ValueError("orders_count cannot be less than 0")

    @staticmethod
    def normalize_name(name: str):
        return "" if name is None else name
