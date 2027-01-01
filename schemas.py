from pydantic import BaseModel,Field,EmailStr
from typing import Literal
from datetime import datetime,date

class ProjectCreate(BaseModel):
    name:str =Field(min_length=1,max_length=100)
    description:str|None =Field(default=None,max_length=200,)
    
class ProjectResponse(BaseModel):
    id:int
    name:str
    description:str|None
    
class CreateTask(BaseModel):
    title:str =Field(min_length=1,max_length=100)
    description:str|None =Field(default=None,max_length=400)
    project_id:int
    due_date:date|None =None
    
    
class UpdateTask(BaseModel):
    title:str =Field(min_length=1,max_length=100)
    description:str|None =Field(default=None,max_length=400)
    project_id:int
    due_date:date|None =None

    
class ResponseTask(BaseModel):
    id:int
    title:str
    description:str|None
    project_id:int
    assigned_to:int|None
    status:str|None
    priority:str
    due_date:date|None
    created_at:datetime
    
class UpdatePriority(BaseModel):
    task_id:int
    priority:Literal["low","medium","high"]
    
class UpdateStatus(BaseModel):
    status:Literal["pending","in_progress","completed"]

class AssignTask(BaseModel):
    task_id:int
    user_id:int
    
class UserRegister(BaseModel):
    username:str =Field(min_length=3,max_length=80)
    email:EmailStr =Field(max_length=100)
    password:str =Field(min_length=8,max_length=128)
    
class MemberAdd(BaseModel):
    email:EmailStr

class MemberResponse(BaseModel):
    id:int
    username:str
    email:str

class UserResponse(BaseModel):
    username:str
    email:str
    role:str

class UserLogin(BaseModel):
    email: EmailStr
    password: str

# from pydantic import BaseModel,Field
# from typing import Literal
# from datetime import datetime

# class ProjectCreate(BaseModel):
#     name:str =Field(min_length=1,max_length=120)
#     description:str|None =Field(default=None,max_length=200,)
    
# class ProjectResponse(BaseModel):
#     id:int
#     name:str
#     description:str|None
    
# class CreateTask(BaseModel):
#     title:str|None =Field(min_length=1,max_length=100)
#     description:str|None =Field(default=None,max_length=400)
#     project_id:int
    
    
# class UpdateTask(BaseModel):
#     title:str =Field(min_length=1,max_length=100)
#     description:str|None =Field(default=None,max_length=400)
#     project_id:int

    
# class ResponseTask(BaseModel):
#     id:int
#     title:str
#     description:str|None
#     project_id:int
#     assigned_to:int|None
#     status:str|None
#     priority:str
#     created_at:datetime
    
# class UpdatePriority(BaseModel):
#     task_id:int
#     priority:Literal["low","medium","high"]
    
# class UpdateStatus(BaseModel):
#     status:Literal["pending","in_progress","completed"]

# class AssignTask(BaseModel):
#     task_id:int
#     user_id:int
    
# class UserRegister(BaseModel):
#     username:str
#     email:str
#     password:str
#     role:str
    
# class UserResponse(BaseModel):
#     username:str
#     email:str
#     role:str

# class UserLogin(BaseModel):
#     email: str
#     password: str