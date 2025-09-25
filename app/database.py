import os
from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from dotenv import load_dotenv

load_dotenv()

# The database URL should point to a local SQLite file.
SQLALCHEMY_DATABASE_URL = "sqlite:///./recommendations.db"

# Create the SQLAlchemy engine.
# The check_same_thread argument is needed only for SQLite.
engine = create_engine(
    SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False}
)

# Each instance of the SessionLocal class will be a new database session.
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# This is the crucial part. We create a Base class.
# Our ORM models (in models.py) will inherit from this class.
Base = declarative_base()

# A new dependency for getting a DB session that can be used outside of a request
# e.g., in a startup script.
def get_db_session():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

