from mongoengine import connect


def init_mongo(
        host: str, port: int, db_name: str, username: str = None,
        password: str = None, auth_source: str = "admin"):
    if username and password:
        uri = f"mongodb://{username}:{password}@{host}:{port}/{db_name}?authSource={auth_source}"
    else:
        uri = f"mongodb://{host}:{port}/{db_name}"
    return connect(db_name, host=uri)
