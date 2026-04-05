import os
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base
from sqlalchemy.exc import OperationalError

# Default host matches Docker Compose service name smart-inventory-db on smart-inventory-net
_DEFAULT_DB_URL = "postgresql://inventory:inventory123@smart-inventory-db:5432/inventory_db"

POSSIBLE_URLS = [
    os.getenv("DATABASE_URL"),
    _DEFAULT_DB_URL,
]

def get_engine():
    """Return the first working SQLAlchemy engine."""
    for url in POSSIBLE_URLS:
        if not url:
            continue
        try:
            temp_engine = create_engine(
                url,
                pool_pre_ping=True,
                echo=True,
                connect_args={"connect_timeout": 5},
            )
            connection = temp_engine.connect()
            connection.close()
            print(f"✅ Connected successfully to: {url}")
            return temp_engine
        except Exception:
            print(f"⚠️ Waiting for database, trying: {url}")
    return None

engine = get_engine()

if not engine:
    print("❌ Critical: Could not connect to database container!")
    engine = create_engine(_DEFAULT_DB_URL)

SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine,
)

Base = declarative_base()
