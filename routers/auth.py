from fastapi import APIRouter,Depends,HTTPException
from database import get_db
from models import User
from schemas import UserRegister,UserResponse,UserLogin
from sqlalchemy.orm import Session
from pwdlib import PasswordHash 
# from fastapi.security import OAuth2PasswordRequestForm

from security import create_access_token, get_current_user

router=APIRouter(prefix="/auth",tags=["authentication"])

password_hash = PasswordHash.recommended()

@router.post("/register", response_model=UserResponse, status_code=201)
def create_user(user: UserRegister, db: Session = Depends(get_db)):
    if db.query(User).filter(User.email == user.email).first():
        raise HTTPException(status_code=409, detail="Email already registered")

    new_user = User(
        username=user.username,
        email=user.email,
        password=password_hash.hash(user.password),
    )
    db.add(new_user)
    db.commit()
    db.refresh(new_user)
    return new_user


@router.post("/login")
def login(data:UserLogin, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.email == data.email).first()
    if not user or not password_hash.verify(data.password, user.password):
        raise HTTPException(status_code=401, detail="Invalid email or password")
    return {"access_token": create_access_token(user.id), "token_type": "bearer"}


@router.get("/me", response_model=UserResponse)
def me(current_user: User = Depends(get_current_user)):
    return current_user