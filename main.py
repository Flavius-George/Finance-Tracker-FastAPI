from fastapi import FastAPI, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import select
import models,schemas,crud, security
from database import engine, get_db
from fastapi.security import OAuth2PasswordRequestForm, OAuth2PasswordBearer
from fastapi.middleware.cors import CORSMiddleware
from jose import JWTError, jwt
from datetime import timedelta
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse


oauth2_scheme = OAuth2PasswordBearer(tokenUrl="token")

def get_current_user(token: str = Depends(oauth2_scheme), db: Session = Depends(get_db)):
    credentials_exception = HTTPException(
        status_code=401,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    try:
        payload = jwt.decode(token, security.SECRET_KEY, algorithms=[security.ALGORITHM])
        email: str = payload.get("sub")
        if email is None:
            raise credentials_exception
    except JWTError:
        raise credentials_exception

    user = db.scalar(select(models.User).where(models.User.email == email))
    if user is None:
        raise credentials_exception
    return user


models.BaseClass.metadata.create_all(bind=engine)

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], # Pe viitor poți pune aici doar link-ul site-ului tău
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)



@app.post("/categories/",response_model=schemas.Category)
def POST_create_category(category: schemas.CategoryCreate,db: Session=Depends(get_db)):
    return crud.create_category(db=db, category=category )

@app.post("/transactions/", response_model=schemas.Transaction)
def POST_create_transaction(transaction: schemas.TransactionCreate, db: Session = Depends(get_db), current_user: models.User = Depends(get_current_user)):
    return crud.create_transaction(db=db, transaction=transaction, user_id=current_user.id)

@app.get("/categories/",response_model=list[schemas.Category])
def GET_get_categories(db:Session=Depends(get_db)):
    return crud.get_categories(db=db)



@app.get("/transactions/", response_model=list[schemas.Transaction])
def GET_get_transactions(db: Session = Depends(get_db), current_user: models.User = Depends(get_current_user)):
    return crud.get_transactions(db=db, user_id=current_user.id)



@app.put("/transactions/{transaction_id}", response_model=schemas.Transaction)
def PUT_update_transaction(transaction_id: int, transaction_data: schemas.TransactionUpdate, db: Session = Depends(get_db), current_user: models.User = Depends(get_current_user)):
    updated = crud.update_transaction(db, transaction_id, transaction_data, user_id=current_user.id)
    if not updated:
        raise HTTPException(status_code=404, detail="Transaction not found")
    return updated


@app.put("/categories/{category_id}", response_model=schemas.Category)
def PUT_update_category(category_id: int, category_data: schemas.CategoryUpdate, db: Session = Depends(get_db)):
    updated = crud.update_category(db, category_id, category_data) 
    if not updated:
        raise HTTPException(status_code=404, detail="Category not found")
    return updated




@app.delete("/categories/{category_id}")
def DELETE_delete_category(category_id: int, db : Session = Depends(get_db)):
    success = crud.delete_category(db,category_id)

    if not success:
        raise HTTPException(status_code=404,detail="Catgory not found")
    
    return {"message": f"Category {category_id} deleted successfully"}


@app.delete("/transactions/{transaction_id}")
def DELETE_delete_transaction(
    transaction_id: int, 
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user) 
):
    
    success = crud.delete_transaction(db, transaction_id, user_id=current_user.id) 
    
    if not success:
        raise HTTPException(status_code=404,detail="Transaction not found")
    
    return {"message": f"Transaction {transaction_id} deleted successfully"}


@app.get("/report/financial-summary", response_model=dict[str,float])
def GET_get_financial_summary(db: Session = Depends(get_db), current_user: models.User = Depends(get_current_user)):
    return crud.get_financial_summary(db, user_id=current_user.id)

@app.get("/report/expenses-per-category", response_model=dict[str,float])
def GET_get_expenses_per_category(
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user) 
):
    
    return crud.get_expenses_per_category(db, user_id=current_user.id)

@app.post("/users/",response_model=schemas.User)
def POST_create_user(new_user:schemas.UserCreate,db:Session=Depends(get_db)):
    existing_user = db.scalar(select(models.User).where(models.User.email==new_user.email))
    if existing_user:
        raise HTTPException(status_code=400, detail="Email already registered, Try logging in")
    
    return crud.create_user(db,new_user)



@app.post("/token")
def login_for_access_token(
    form_data: OAuth2PasswordRequestForm = Depends(), 
    db: Session = Depends(get_db)
):
    # 1. Search user in db by
    # Note: OAuth2PasswordRequestForm uses the "username" field
    # even though there it takes the email as an input
    user = db.scalar(select(models.User).where(models.User.email == form_data.username))
    
    # verify if the username and password is correct
    if not user or not security.verify_password(form_data.password, user.hashed_password):
        raise HTTPException(
            status_code=401,
            detail="Email sau parola incorecta",
            headers={"WWW-Authenticate": "Bearer"},
        )

    # 3. if everything is ok we generate JWT
    access_token_expires = timedelta(minutes=security.ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = security.create_access_token(
        data={"sub": user.email}, #"sub" subject is the identifier
        expires_delta=access_token_expires
    )

    # return token as a dictionary
    return {"access_token": access_token, "token_type": "bearer"}

@app.get("/users/me/", response_model=schemas.User)
def read_users_me(current_user: models.User = Depends(get_current_user)):
    return current_user


#  tell fastapi to allow access to static folder
app.mount("/static", StaticFiles(directory="static"), name="static")

#  when user enters on base link give it HTML page
@app.get("/")
def serve_frontend():
    return FileResponse("static/index.html")