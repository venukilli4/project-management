from fastapi import APIRouter,Depends,HTTPException
from sqlalchemy import or_
from sqlalchemy.orm import Session

from database import get_db
from models import Project,User,Task
from schemas import ProjectCreate,ProjectResponse,MemberAdd,MemberResponse
from security import get_current_user, check_project_access

router=APIRouter(prefix="/project",tags=["Project"])


@router.post("/",response_model=ProjectResponse, status_code=201)
def create_project(project:ProjectCreate,
                   db:Session =Depends(get_db),
                   current_user: User = Depends(get_current_user)):
    new_project=Project(name=project.name,
                        description=project.description,
                        owner_id=current_user.id)
    db.add(new_project)
    db.commit()
    db.refresh(new_project)
    return new_project
    

def get_owned_project(project_id:int,
                      db:Session =Depends(get_db),
                      current_user: User = Depends(get_current_user)) -> Project:
    project=db.get(Project,project_id)
    if not project:
        raise HTTPException(status_code=404,detail="project not found")
    check_project_access(project,current_user)
    return project


def get_viewable_project(project_id:int,
                         db:Session =Depends(get_db),
                         current_user: User = Depends(get_current_user)) -> Project:
    project=db.get(Project,project_id)
    if not project:
        raise HTTPException(status_code=404,detail="project not found")
    if current_user not in project.members:
        check_project_access(project,current_user)
    return project


@router.get("/",response_model=list[ProjectResponse])
def get_projects(db:Session =Depends(get_db),
                 current_user: User = Depends(get_current_user)):
    query=db.query(Project)
    if current_user.role!="admin":
        query=query.filter(or_(
            Project.owner_id==current_user.id,
            Project.members.any(User.id==current_user.id),
        ))
    return query.all()


@router.get("/{project_id}",response_model=ProjectResponse)
def one_project(project:Project =Depends(get_viewable_project)):
    return project


@router.put("/{project_id}",response_model=ProjectResponse)
def update_project(update:ProjectCreate,
                   project:Project =Depends(get_owned_project),
                   db:Session =Depends(get_db)):
    project.name=update.name
    project.description=update.description
    db.commit()
    return project


@router.delete("/{project_id}")
def delete_project(project:Project =Depends(get_owned_project),
                   db:Session =Depends(get_db)):
    db.delete(project)
    db.commit()
    return {"message":"deleted successfully"}


@router.post("/{project_id}/members",response_model=MemberResponse,status_code=201)
def add_member(data:MemberAdd,
               project:Project =Depends(get_owned_project),
               db:Session =Depends(get_db)):
    user=db.query(User).filter(User.email==data.email).first()
    if not user:
        raise HTTPException(status_code=404,detail="user not found")
    if user in project.members:
        raise HTTPException(status_code=409,detail="already a member")
    project.members.append(user)
    db.commit()
    return user


@router.get("/{project_id}/members",response_model=list[MemberResponse])
def get_members(project:Project =Depends(get_viewable_project)):
    return project.members


@router.delete("/{project_id}/members/{user_id}")
def remove_member(user_id:int,
                  project:Project =Depends(get_owned_project),
                  db:Session =Depends(get_db)):
    user=db.get(User,user_id)
    if user not in project.members:
        raise HTTPException(status_code=404,detail="member not found")
    project.members.remove(user)
    # a removed member should not keep access through assigned tasks
    db.query(Task).filter(Task.project_id==project.id,
                          Task.assigned_to==user_id).update({"assigned_to":None})
    db.commit()
    return {"message":"member removed"}

# from fastapi import APIRouter,Depends,HTTPException
# from sqlalchemy.orm import Session

# from database import get_db
# from models import Project,User
# from schemas import ProjectCreate,ProjectResponse
# from security import get_current_user

# router=APIRouter(prefix="/project",tags=["Project"])


# @router.post("/",response_model=ProjectResponse, status_code=201)
# def create_project(project:ProjectCreate,
#                    db:Session =Depends(get_db),
#                    current_user: User = Depends(get_current_user)):
#     new_project=Project(name=project.name,
#                         description=project.description,
#                         owner_id=current_user.id)
#     db.add(new_project)
#     db.commit()
#     db.refresh(new_project)
#     return new_project
    

# @router.get("/",response_model=list[ProjectResponse])
# def get_projects(db:Session =Depends(get_db)):
    
#     all_projects=db.query(Project).all()
    
#     return all_projects

# @router.get("/{project_id}",
#             response_model=ProjectResponse)
# def one_project(project_id:int,
#                 db:Session =Depends(get_db)):
    
#     one_project=db.query(Project).filter(Project.id==project_id).first()
#     if not one_project:
#         raise HTTPException(status_code=404,detail="project not found")
    
#     return one_project
    
# @router.put("/{project_id}",
#             response_model=ProjectResponse)
# def update_project(project_id:int,
#                    update:ProjectCreate,
#                    db:Session =Depends(get_db)):
#     project=db.query(Project).filter(Project.id==project_id).first()
#     if not project:
#         raise HTTPException(
#             status_code=404,
#             detail="project not found"
#             )
    
#     project.name=update.name
#     project.description=update.description
    
#     db.commit()
#     return project

# @router.delete("/{project_id}")
# def delete_project(project_id:int,
#                    db:Session =Depends(get_db)):
#     project=db.query(Project).filter(Project.id==project_id).first()
    
#     if not project:
#         raise HTTPException(status_code=404,
#                             detail="project not found")
#     db.delete(project)
#     db.commit()
#     return {"message":"deleted successfully"}