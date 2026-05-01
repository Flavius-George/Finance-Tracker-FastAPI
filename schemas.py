from typing import Optional
from pydantic import BaseModel, ConfigDict
from datetime import date as timedate
from datetime import datetime 


class CategoryBase(BaseModel):
    name: str
    type: Optional[str] = None 


class CategoryCreate(CategoryBase):
    pass

class CategoryUpdate(BaseModel):
    name: Optional[str] = None
    type: Optional[str]= None


class Category(CategoryBase):
    id: int
    model_config = ConfigDict(from_attributes=True)


class ExchangeRateBase(BaseModel):
    currency_code: str
    rate_to_usd: float
    last_updated: Optional[datetime] = None 


class ExchangeRateCreate(ExchangeRateBase):
    pass


class ExchangeRate(ExchangeRateBase):
    id: int
    model_config = ConfigDict(from_attributes=True)
    

class TransactionBase(BaseModel):
    amount: float
    category_id: Optional[int] = None # 
    description: Optional[str] = None
    date: Optional[timedate] = None 


class TransactionCreate(TransactionBase):
    pass


class TransactionUpdate(BaseModel):
    amount: Optional[float] = None
    category_id: Optional[int] = None 
    description: Optional[str] = None


class Transaction(TransactionBase):
    id: int
    user_id: int
    model_config = ConfigDict(from_attributes=True)


class FinancialSummary(BaseModel):
    total_income:float
    total_expenses: float
    net_balance: float


class UserBase(BaseModel):
    email: str
   


class User(UserBase):
    id: int
    model_config=ConfigDict(from_attributes=True)


class UserCreate(UserBase):
    password: str


class UserUpdate(BaseModel):
    email: Optional[str] = None
    password: Optional[str]= None
