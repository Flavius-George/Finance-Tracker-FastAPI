from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker,DeclarativeBase



SQLALCHEMY_DATABASE_URL = "postgresql://admin:pass@localhost:5432/finance_db"

engine = create_engine(SQLALCHEMY_DATABASE_URL)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

class BaseClass(DeclarativeBase):
    pass

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


   

