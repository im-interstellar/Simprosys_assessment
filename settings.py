from sqlalchemy import create_engine, Column, String, Integer, Float, Boolean
from sqlalchemy.orm import sessionmaker, DeclarativeBase
from sqlalchemy.sql import func

class Base(DeclarativeBase):
    pass

engine = create_engine("sqlite://")
Base.metadata.create_all(engine)

SessionLocal = sessionmaker(bind=engine)
class User(Base):
    __tablename__ = "User"

    email = Column(String(100),unique_key=True, nullable=False)

class Product(Base):
    __tablename__ = "Product"
    id = Column(Integer, primary_key=True, unique_key=True)
    category_id = Column(Integer, nullable=True)
    title = Column(String(100), nullable=True)
    description = Column(String(100), nullable=True)
    price = Column(Float, nullable=True)
    status = Column(Boolean, default=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), on_update=func.now())

class Category(Base):
    __tablename__ = "Category"

    id = Column(Integer, primary_key=True, unique_key=True)
    name = Column(String(50), nullable=False)
    
def get_db():
    try:
        cnxn = SessionLocal()
        yield cnxn
        cnxn.commit()
    except:
        cnxn.rollback()
        raise
    finally:
        cnxn.close()