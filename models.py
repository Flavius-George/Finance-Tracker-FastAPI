from typing import List, Optional
from sqlalchemy import Integer, String, Float, Date, DateTime, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship
from database import BaseClass
from datetime import date as timedate
from datetime import datetime




class Category(BaseClass):
    __tablename__="categories"
    id: Mapped[int] = mapped_column(Integer,primary_key=True)
    name: Mapped[str] = mapped_column(String(100),nullable=False)
    type: Mapped[Optional[str]] = mapped_column(String(20),nullable=True)

    #A category can have many transactions   
    transactions: Mapped[List["Transaction"]] = relationship(back_populates="category")
    

class ExchangeRate(BaseClass):
    __tablename__="exchange_rates"
    id: Mapped[int]=mapped_column(Integer,primary_key=True)
    currency_code: Mapped[str]=mapped_column(String(3), nullable=False)
    rate_to_usd: Mapped[float]=mapped_column(Float, nullable=False)
    last_updated: Mapped[Optional[datetime]] = mapped_column(DateTime, nullable=True)
    

class Transaction(BaseClass):
    __tablename__="transactions"
    id: Mapped[int] = mapped_column(Integer,primary_key=True)
    amount: Mapped[float] = mapped_column(Float,nullable=False)
    category_id: Mapped[Optional[int]] = mapped_column(Integer,ForeignKey("categories.id"), nullable=True)
    description: Mapped[Optional[str]] = mapped_column(String, nullable=True)
    date: Mapped[Optional[timedate]] = mapped_column(Date, nullable=True)

    user_id: Mapped[int] = mapped_column(Integer, ForeignKey("users.id"), nullable=False)

    owner: Mapped["User"] = relationship(back_populates="transactions")

    #A transaction belongs to a single category
    category: Mapped[Optional["Category"]] = relationship(back_populates="transactions")

class User(BaseClass):
    __tablename__="users"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    email: Mapped[str] = mapped_column(String, unique=True, nullable=False)
    hashed_password: Mapped[str] = mapped_column(String, nullable=False)

    #An user has many transactions
    transactions: Mapped[List["Transaction"]] = relationship(back_populates="owner")

    


