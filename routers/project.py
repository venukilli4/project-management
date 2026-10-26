from fastapi import APIRouter,Depends,HTTPException
from sqlalchemy.orm import Session

from database import get_db
from models import Project
from schemas import ProjectCreate,ProjectResponse


router=APIRouter(prefix="/project",tags=["Project"])


@router.post("/")
def create_project(project:ProjectCreate,
                   db:Session =Depends(get_db)):
    new_project=Project(name=project.name,
                        description=project.description)
    db.add(new_project)
    db.commit()
    
    return {"successfully created"}
@router.get("/",response_model=list[ProjectResponse])
def get_projects(db:Session =Depends(get_db)):
    
    all_projects=db.query(Project).all()
    
    return all_projects
@router.get("/{project_id}",response_model=ProjectResponse)
def one_project(project_id:int,db:Session =Depends(get_db)):
    
    one_project=db.query(Project).filter(Project.id==project_id).first()
    if not one_project:
        raise HTTPException(status_code=404,detail="project not found")
    
    return one_project
    
@router.put("/{project_id}",response_model=ProjectResponse)
def update_project(project_id:int,
                   update:ProjectCreate,
                   db:Session =Depends(get_db)):
    project=db.query(Project).filter(Project.id==project_id).first()
    if not project:
        raise HTTPException(status_code=404,detail="project not found")
    
    project.name=update.name
    project.description=update.description
    
    db.commit()
    return project
@router.delete("/{project_id}")
def delete_project(project_id:int,db:Session =Depends(get_db)):
    project=db.query(Project).filter(Project.id==project_id).first()
    if not project:
        raise HTTPException(status_code=404,detail="project not found")
    db.delete(project)
    db.commit()
    return {"message":"deleted successfully"}
