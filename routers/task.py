from fastapi import APIRouter,Depends,HTTPException,Query
from models import Task,Project,User
from schemas import CreateTask,ResponseTask,UpdateStatus,AssignTask,UpdatePriority,UpdateTask
from database import get_db
from sqlalchemy.orm import Session
from typing import Literal

router=APIRouter(prefix="/tasks",tags=["task"])


@router.post("/")
def create_task(task:CreateTask,db:Session =Depends(get_db)):
    project=db.query(Project).filter(Project.id==task.project_id).first()
    if not project:
        raise HTTPException (status_code=404,detail="project not found")
    new_one=Task(title=task.title,
                 description=task.description,
                 project_id=task.project_id,
                )
    
    db.add(new_one)
    db.commit()

    return {"message":"created successfully"}

@router.get("/",response_model=list[ResponseTask])
def get_tasks(status:Literal["pending","in_progress","completed"] =Query(None),
              priority:Literal["low","medium","high"] =Query(None),
              assigned_to: int | None = Query(None),
              page:int =Query(1,ge=1),
              limit:int =Query(5,ge=5,le=100),
              sort_order:Literal["asc","desc"] =Query("asc"),
              db:Session =Depends(get_db)):
    off_set=(page-1)*limit
    
    if status is not None and priority is not None and assigned_to is not None:
        tasks=db.query(Task).filter(Task.status==status,
                                    Task.priority==priority,
                                    Task.assigned_to==assigned_to)
        if sort_order == "asc":
            tasks=tasks.order_by(Task.created_at.asc())
        else:
            tasks=tasks.order_by(Task.created_at.desc())
        tasks=tasks.offset(off_set).limit(limit).all()
        
    elif status is not None and priority is not None:
        tasks=db.query(Task).filter(Task.status==status,
                                    Task.priority==priority) 
        if sort_order == "asc":
            tasks=tasks.order_by(Task.created_at.asc())
        else:
            tasks=tasks.order_by(Task.created_at.desc())
        tasks=tasks.offset(off_set).limit(limit).all()
        
    elif status is not None and assigned_to is not None:
        tasks=db.query(Task).filter(Task.status==status,
                                    Task.assigned_to==assigned_to)
        if sort_order == "asc":
            tasks=tasks.order_by(Task.created_at.asc())
        else:
            tasks=tasks.order_by(Task.created_at.desc())
        tasks=tasks.offset(off_set).limit(limit).all()
         
    elif priority is not None and assigned_to is not None:
        tasks=db.query(Task).filter(Task.priority==priority,
                                    Task.assigned_to==assigned_to)
        if sort_order == "asc":
            tasks=tasks.order_by(Task.created_at.asc())
        else:
            tasks=tasks.order_by(Task.created_at.desc())
        tasks=tasks.offset(off_set).limit(limit).all() 
           
    elif status is not None:
        tasks=db.query(Task).filter(Task.status==status)
        if sort_order == "asc":
            tasks=tasks.order_by(Task.created_at.asc())
        else:
            tasks=tasks.order_by(Task.created_at.desc())
        tasks=tasks.offset(off_set).limit(limit).all()
        
    elif priority is not None:
        tasks=db.query(Task).filter(Task.priority==priority)
        if sort_order == "asc":
            tasks=tasks.order_by(Task.created_at.asc())
        else:
            tasks=tasks.order_by(Task.created_at.desc())
        tasks=tasks.offset(off_set).limit(limit).all()
        
    elif assigned_to is not None:
        tasks = db.query(Task).filter(Task.assigned_to==assigned_to)
        if sort_order == "asc":
            tasks=tasks.order_by(Task.created_at.asc())
        else:
            tasks=tasks.order_by(Task.created_at.desc())
        tasks=tasks.offset(off_set).limit(limit).all()
        
    else:
        if sort_order =="asc":
            tasks=db.query(Task).order_by(Task.created_at.asc()).offset(
            off_set).limit(limit).all()
        else:
            tasks=db.query(Task).order_by(Task.created_at.desc()).offset(
            off_set).limit(limit).all()

    return tasks

@router.get("/{task_id}",response_model=ResponseTask)
def get_one_task(task_id:int,db:Session =Depends(get_db)):
    
    task=db.query(Task).filter(Task.id==task_id).first()
    
    if not task :
        raise HTTPException(status_code=404,detail="task not found")
    return task

@router.put("/{task_id}",response_model=ResponseTask)
def update_task(task_id:int,update:UpdateTask,db:Session =Depends(get_db)):
    
    task=db.query(Task).filter(Task.id==task_id).first()
    if not task:
        raise HTTPException (
            status_code=404,
            detail="task not found")
    project=db.query(Project).filter(Project.id==update.project_id).first()
    if not project:
        raise HTTPException(
            status_code=404,
            detail="project not found")
    task.title=update.title
    task.description=update.description
    task.project_id=update.project_id
    
    db.commit()
    return task

@router.delete("/{task_id}")
def delete_task(task_id:int,db:Session =Depends(get_db)):
    task=db.query(Task).filter(Task.id==task_id).first()
    if not task:
        raise HTTPException(status_code=404,detail="task not fount")
    
    db.delete(task)
    db.commit()
    return {"message": "dleted successfully"}



@router.patch("/{task_id}/status")
def update_status(task_id:int,
                  update:UpdateStatus,
                  db:Session =Depends(get_db)):
    task=db.query(Task).filter(Task.id==task_id).first()
    if not task:
        raise HTTPException(status_code=404,detail="task not found")
    task.status=update.status
    
    db.commit()
    return {"message":"successfully updated_status"}

@router.patch("/assign")
def assign_task(assign:AssignTask,
                db:Session =Depends(get_db)):
    task=db.query(Task).filter(Task.id==assign.task_id).first()
    if not task:
        raise HTTPException(status_code=404,detail="task not fount")
    user=db.query(User).filter(User.id==assign.user_id).first()
    if not user :
        raise HTTPException(status_code=404,detail="user not found")
    task.assigned_to=assign.user_id
    
    db.commit()
    
    return {"message":"task assigned successfully",
            "task_id":task.id,
            "assigned_to":task.assigned_to}
    
@router.patch("/priority")
def update_priority(data:UpdatePriority,
                    db:Session =Depends(get_db)):
    task=db.query(Task).filter(Task.id==data.task_id).first()
    if not task:
        raise HTTPException(status_code=404,detail="task not found")
    task.priority=data.priority
    
    db.commit()
    return {"messager":"priority successfully updated"}
    

         