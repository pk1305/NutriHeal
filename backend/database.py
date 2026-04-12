"""
database.py — MySQL Connection & Session Management
Uses SQLAlchemy ORM with connection pooling
"""

from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from sqlalchemy.engine.url import URL
from config import settings

# Robustly create database URL using building blocks (handles special chars automatically)
DATABASE_URL = URL.create(
    drivername="mysql+pymysql",
    username=settings.DB_USER,
    password=str(settings.DB_PASSWORD),
    host=settings.DB_HOST,
    port=settings.DB_PORT,
    database=settings.DB_NAME
)

engine = create_engine(
    DATABASE_URL,
    pool_size=10,           # Max persistent connections
    max_overflow=20,        # Extra connections when pool is full
    pool_pre_ping=True,     # Test connection before using (avoids stale connections)
    echo=False              # Set True during dev to see SQL queries
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()


def get_db():
    """
    Dependency injected into every route that needs DB access.
    Usage in router:
        def my_route(db: Session = Depends(get_db)):
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def create_tables():
    """Create all tables defined in models (run once at startup)."""
    import models.all_models  # registered with Base via the import
    Base.metadata.create_all(bind=engine)
    print("✅ All tables created successfully.")
