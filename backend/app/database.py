from pathlib import Path
from sqlalchemy import create_engine,event
from sqlalchemy.orm import DeclarativeBase,sessionmaker
import os
BASE_DIR=Path(__file__).resolve().parent.parent
DATABASE_PATH=BASE_DIR/"rolefit.db"
DATABASE_URL=os.getenv("DATABASE_URL",f"sqlite:///{DATABASE_PATH}")
if DATABASE_URL.startswith("postgresql://"):
    DATABASE_URL=DATABASE_URL.replace("postgresql://","postgresql+psycopg://",1)
connect_args={}
if DATABASE_URL.startswith("sqlite"):
    connect_args={"check_same_thread":False}
engine=create_engine(DATABASE_URL,connect_args=connect_args)
if DATABASE_URL.startswith("sqlite"):
    @event.listens_for(engine,"connect")
    def enable_sqlite_foreign_keys(dbapi_connection,connection_record):
        cursor=dbapi_connection.cursor()
        cursor.execute("PRAGMA foreign_keys=ON")
        cursor.close()
SessionLocal=sessionmaker(autocommit=False,
autoflush=False,
bind=engine)
class Base(DeclarativeBase):
    pass
def get_db():
    db=SessionLocal()
    try:
        yield db
    finally:
        db.close()