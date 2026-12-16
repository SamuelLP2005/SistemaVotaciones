import os
from dotenv import load_dotenv 
from sqlalchemy import create_engine
from sqlalchemy.orm import declarative_base, sessionmaker
load_dotenv()

USER = os.getenv("DB_USER")
PASSWORD = os.getenv("DB_PASSWORD")
HOST = os.getenv("DB_HOST")
PORT = os.getenv("DB_PORT")
NAME = os.getenv("DB_NAME")

DATABASE_URL = f"mysql+pymysql://{USER}:{PASSWORD}@{HOST}:{PORT}/{NAME}"

engine=create_engine(DATABASE_URL)

Sessionlocal = sessionmaker(bind=engine, autoflush=False)
Base = declarative_base()

def get_db ():
    conexion = Sessionlocal()
    try:
        yield conexion
    finally:
        conexion.close()