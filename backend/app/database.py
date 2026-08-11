from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base
from dotenv import load_dotenv
from sqlalchemy import text

import urllib
import os


# --------------------------------
# Load .env
# --------------------------------

BASE_DIR = os.path.dirname(
    os.path.dirname(
        os.path.abspath(__file__)
    )
)

ENV_PATH = os.path.join(BASE_DIR, ".env")

load_dotenv(ENV_PATH)


# --------------------------------
# Environment variables
# --------------------------------

server = os.getenv("DB_SERVER")
database = os.getenv("DB_DATABASE")
driver = os.getenv("DB_DRIVER")


print("DB_SERVER:", server)
print("DB_DATABASE:", database)
print("DB_DRIVER:", driver)


# --------------------------------
# Connection string
# --------------------------------

connection_string = (
    f"DRIVER={{{driver}}};"
    f"SERVER={server};"
    f"DATABASE={database};"
    "Trusted_Connection=yes;"
    "TrustServerCertificate=yes;"
)


# --------------------------------
# SQLAlchemy URL
# --------------------------------

connection_url = (
    "mssql+pyodbc:///?odbc_connect="
    + urllib.parse.quote_plus(connection_string)
)


# --------------------------------
# Engine
# --------------------------------

engine = create_engine(
    connection_url,
    echo=True
)


# --------------------------------
# Session
# --------------------------------

SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine
)


# --------------------------------
# Base
# --------------------------------

Base = declarative_base()


# --------------------------------
# Database dependency
# --------------------------------

def get_db():

    db = SessionLocal()

    try:
        yield db

    finally:
        db.close()


# --------------------------------
# Test Database Connection
# --------------------------------
try:

    with engine.connect() as conn:

        result = conn.execute(
            text("SELECT DB_NAME()")
        )

        print("SQL Server Connected Successfully!")

        print(
            "Current Database:",
            result.scalar()
        )

except Exception as e:

    print("Database Connection Failed!")

    print("Error:", e)