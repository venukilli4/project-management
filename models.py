from sqlalchemy import Column,String,Integer,DateTime,ForeignKey
from database import Base
from datetime import datetime,timezone



class Project(Base):
    __tablename__="projects"
    id=Column(Integer,primary_key=True,autoincrement=True)
    name=Column(String(100),nullable=False)
    description=Column(String(200))
    created_at=Column(DateTime(timezone=True),default=lambda:datetime.now(timezone.utc))
    owner_id=Column(Integer)
    
class Task(Base):
    __tablename__="tasks"
    id=Column(Integer,primary_key=True,autoincrement=True)
    title=Column(String(100),nullable=False)
    project_id=Column(Integer,ForeignKey("projects.id"),nullable=False)
    description=Column(String(500))
    assigned_to=Column(Integer,ForeignKey("users.id"),nullable=True)
    status=Column(String(100),default="pending")    
    priority=Column(String(100),default="medium")
    created_at=Column(DateTime(timezone=True),
                      default=lambda:datetime.now(timezone.utc))
    
class User(Base):
    __tablename__="users"
    id=Column(Integer, primary_key=True, autoincrement=True)
    username=Column(String(80),nullable=False)
    email=Column(String(100),unique=True,nullable=False)
    password=Column(String(250),nullable=False)
    role=Column(String(20),nullable=False,default="team_member")
    
    
    
