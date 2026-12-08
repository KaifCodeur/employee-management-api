from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, sessionmaker

DATABASE_URL = "sqlite:///./employees.db"

# check_same_thread=False is needed because FastAPI may use
# the connection from different threads.
engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False)


class Base(DeclarativeBase):
    pass


def get_db():
    """Yield a DB session per request and always close it afterwards."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()