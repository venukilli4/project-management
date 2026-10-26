from fastapi import APIRouter,Depends
from database import get_db
from models import User
from schemas import UserRegister,UserResponse
from sqlalchemy.orm import Session


router=APIRouter(prefix="/auth",tags=["authentication"])


@router.post("/register",response_model=UserResponse)
def create_user(user:UserRegister,db:Session =Depends(get_db)):
    new_user=User.model_validate(user)
    
    db.add(new_user)
    return {"message":"registered successfully"}



