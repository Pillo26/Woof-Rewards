from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

# Generamos un archivo local llamado pawtrack_mvp.db
SQLALCHEMY_DATABASE_URL = "sqlite:///./pawtrack_mvp.db"

# check_same_thread=False es necesario solo para SQLite en FastAPI
engine = create_engine(
    SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False}
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)