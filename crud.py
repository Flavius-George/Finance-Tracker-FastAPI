from sqlalchemy import select, func
from sqlalchemy.orm import Session
import models, schemas, security

def get_categories(db: Session):
    return db.scalars(select(models.Category)).all()

def create_category(db: Session, category: schemas.CategoryCreate):
    db_category = models.Category(**category.model_dump())
    db.add(db_category)
    db.commit()
    db.refresh(db_category)
    return db_category

# filter by user id
def get_transactions(db: Session, user_id: int):
    return db.scalars(
        select(models.Transaction).where(models.Transaction.user_id == user_id)
    ).all()

# user id injection at create time
def create_transaction(db: Session, transaction: schemas.TransactionCreate, user_id: int):
    db_transaction = models.Transaction(**transaction.model_dump(), user_id=user_id)
    db.add(db_transaction)
    db.commit()
    db.refresh(db_transaction)
    return db_transaction

# update transaction
def update_transaction(db: Session, transaction_id: int, transaction_data: schemas.TransactionUpdate, user_id: int):
    stmt = select(models.Transaction).where(
        models.Transaction.id == transaction_id, 
        models.Transaction.user_id == user_id
    )
    db_transaction = db.scalar(stmt)
    if db_transaction:
        update_data = transaction_data.model_dump(exclude_unset=True)
        for key, value in update_data.items():
            setattr(db_transaction, key, value)
        db.commit()
        db.refresh(db_transaction)
        return db_transaction
    return None

def update_category(db: Session, category_id: int, category_data: schemas.CategoryUpdate):
    db_category = db.get(models.Category, category_id)
    if db_category:
        update_data = category_data.model_dump(exclude_unset=True)
        for key, value in update_data.items():
            setattr(db_category, key, value)
        db.commit()
        db.refresh(db_category)
        return db_category
    return None

def delete_category(db: Session, category_id: int):
    db_category = db.get(models.Category, category_id)
    if db_category:
        db.delete(db_category)
        db.commit()
        return True
    return False

# secure delete
def delete_transaction(db: Session, transaction_id: int, user_id: int):
    stmt = select(models.Transaction).where(
        models.Transaction.id == transaction_id, 
        models.Transaction.user_id == user_id
    )
    db_transaction = db.scalar(stmt)
    if db_transaction:
        db.delete(db_transaction)
        db.commit()
        return True
    return False

# financial summary per user
def get_financial_summary(db: Session, user_id: int):
    income_stmt = select(func.sum(models.Transaction.amount)).join(models.Category).where(
        models.Transaction.user_id == user_id,
        models.Category.type == "income"
    )
    income = db.scalar(income_stmt) or 0.0

    expense_stmt = select(func.sum(models.Transaction.amount)).join(models.Category).where(
        models.Transaction.user_id == user_id,
        models.Category.type == "expense"
    )
    expenses = db.scalar(expense_stmt) or 0.0

    return {
        "total_income": income,
        "total_expenses": expenses,
        "net_balance": income - expenses
    }

# category report per user
def get_expenses_per_category(db: Session, user_id: int):
    stmt = select(
        models.Category.name, 
        func.sum(models.Transaction.amount).label("total")
    ).join(models.Transaction).where(
        models.Transaction.user_id == user_id,
        models.Category.type == "expense"
    ).group_by(models.Category.id, models.Category.name)
    
    report = db.execute(stmt).all()
    return {name: total for name, total in report}

# create user with hash
def create_user(db: Session, user: schemas.UserCreate):
    user_data = user.model_dump()
    password = user_data.pop("password")
    hashed_password = security.pwd_context.hash(password)
    
    db_user = models.User(**user_data, hashed_password=hashed_password)
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    return db_user

def get_users(db: Session):
    return db.scalars(select(models.User)).all()

def update_user(db: Session, user_id: int, user_data: schemas.UserUpdate):
    db_user = db.get(models.User, user_id)
    if db_user:
        update_data = user_data.model_dump(exclude_unset=True)
        for key, value in update_data.items():
            if key == "password":
                db_user.hashed_password = security.pwd_context.hash(value)
            else:
                setattr(db_user, key, value)
        db.commit()
        db.refresh(db_user)
        return db_user
    return None