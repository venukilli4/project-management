from sqlalchemy import Column,String,Integer,DateTime,Date,ForeignKey,Table
from database import Base
from datetime import datetime,timezone
from sqlalchemy.orm import relationship



project_members = Table("project_members", Base.metadata,
    Column("project_id", Integer, ForeignKey("projects.id", ondelete="CASCADE"), primary_key=True),
    Column("user_id", Integer, ForeignKey("users.id", ondelete="CASCADE"), primary_key=True))

class Project(Base):
    __tablename__="projects"
    id=Column(Integer,primary_key=True,autoincrement=True)
    name=Column(String(100),nullable=False)
    description=Column(String(200))
    created_at=Column(DateTime(timezone=True),default=lambda:datetime.now(timezone.utc))
    owner_id=Column(Integer,ForeignKey("users.id"), nullable=True)
    
    tasks = relationship("Task", back_populates="project",
                         cascade="all, delete-orphan")
    
    owner = relationship("User", back_populates="projects")
    members = relationship("User", secondary=project_members)
    
class Task(Base):
    __tablename__="tasks"
    id=Column(Integer,primary_key=True,autoincrement=True)
    title=Column(String(100),nullable=False)
    project_id=Column(Integer,ForeignKey("projects.id"),nullable=False)
    description=Column(String(500))
    assigned_to=Column(Integer,ForeignKey("users.id"),nullable=True)
    status=Column(String(100),default="pending")    
    priority=Column(String(100),default="medium")
    due_date=Column(Date,nullable=True)
    created_at=Column(DateTime(timezone=True),
                      default=lambda:datetime.now(timezone.utc))
  
    project = relationship("Project", back_populates="tasks")
    
    assignee = relationship("User", back_populates="assigned_tasks")
    
    
class User(Base):
    __tablename__="users"
    id=Column(Integer, primary_key=True, autoincrement=True)
    username=Column(String(80),nullable=False)
    email=Column(String(100),unique=True,nullable=False)
    password=Column(String(250),nullable=False)
    role=Column(String(20),nullable=False,default="team_member")
    
    projects = relationship("Project", back_populates="owner")
    
    assigned_tasks = relationship("Task", back_populates="assignee")


# from sqlalchemy import Column,String,Integer,DateTime,ForeignKey
# from database import Base
# from datetime import datetime,timezone
# from sqlalchemy.orm import relationship



# class Project(Base):
#     __tablename__="projects"
#     id=Column(Integer,primary_key=True,autoincrement=True)
#     name=Column(String(100),nullable=False)
#     description=Column(String(200))
#     created_at=Column(DateTime(timezone=True),default=lambda:datetime.now(timezone.utc))
#     owner_id=Column(Integer,ForeignKey("users.id"), nullable=True)
    
#     tasks = relationship("Task", back_populates="project")
    
#     owner = relationship("User", back_populates="projects")
    
# class Task(Base):
#     __tablename__="tasks"
#     id=Column(Integer,primary_key=True,autoincrement=True)
#     title=Column(String(100),nullable=False)
#     project_id=Column(Integer,ForeignKey("projects.id"),nullable=False)
#     description=Column(String(500))
#     assigned_to=Column(Integer,ForeignKey("users.id"),nullable=True)
#     status=Column(String(100),default="pending")    
#     priority=Column(String(100),default="medium")
#     created_at=Column(DateTime(timezone=True),
#                       default=lambda:datetime.now(timezone.utc))
  
#     project = relationship("Project", back_populates="tasks")
    
#     assignee = relationship("User", back_populates="assigned_tasks")
    
    
# class User(Base):
#     __tablename__="users"
#     id=Column(Integer, primary_key=True, autoincrement=True)
#     username=Column(String(80),nullable=False)
#     email=Column(String(100),unique=True,nullable=False)
#     password=Column(String(250),nullable=False)
#     role=Column(String(20),nullable=False,default="team_member")
    
#     projects = relationship("Project", back_populates="owner")
    
#     assigned_tasks = relationship("Task", back_populates="assignee")