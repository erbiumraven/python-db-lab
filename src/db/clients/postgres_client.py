from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

def init_postgres(user: str, password: str, host: str, port: int, db_name: str):
    uri = f"postgresql://{user}:{password}@{host}:{port}/{db_name}"
    engine = create_engine(uri, echo=False, future=True)
    SessionLocal = sessionmaker(bind=engine, autocommit=False, autoflush=False)
    return engine, SessionLocal