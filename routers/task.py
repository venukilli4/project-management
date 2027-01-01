from fastapi import APIRouter,Depends,HTTPException,Query
from models import Task,Project,User
from schemas import CreateTask,ResponseTask,UpdateStatus,AssignTask,UpdatePriority,UpdateTask
from database import get_db
from sqlalchemy import or_
from sqlalchemy.orm import Session
from typing import Literal
from security import get_current_user, check_project_access

router=APIRouter(prefix="/tasks",tags=["task"])


def find_task(db:Session, task_id:int) -> Task:
    task=db.get(Task,task_id)
    if not task:
        raise HTTPException(status_code=404,detail="task not found")
    return task


def check_can_work_on(task:Task, user:User):
    # the assignee, the project owner or an admin
    if task.assigned_to!=user.id:
        check_project_access(task.project,user)


@router.post("/")
def create_task(task:CreateTask,db:Session =Depends(get_db),
                current_user:User =Depends(get_current_user)):
    project=db.query(Project).filter(Project.id==task.project_id).first()
    if not project:
        raise HTTPException (status_code=404,detail="project not found")
    check_project_access(project,current_user)
    new_one=Task(title=task.title,
                 description=task.description,
                 project_id=task.project_id,
                 due_date=task.due_date,
                )
    
    db.add(new_one)
    db.commit()

    return {"message":"created successfully"}


@router.get("/", response_model=list[ResponseTask])
def get_tasks(
    status: Literal["pending", "in_progress", "completed"] | None = Query(None),
    priority: Literal["low", "medium", "high"] | None = Query(None),
    assigned_to: int | None = Query(None),
    page: int = Query(1, ge=1),
    limit: int = Query(5, ge=5, le=100),
    sort_order: Literal["asc", "desc"] = Query("asc"),
    db:Session =Depends(get_db),
    current_user:User =Depends(get_current_user)):
    query = db.query(Task)

    if current_user.role != "admin":
        query = query.filter(or_(
            Task.assigned_to == current_user.id,
            Task.project.has(Project.owner_id == current_user.id),
        ))

    if status is not None:
        query = query.filter(Task.status == status)
    if priority is not None:
        query = query.filter(Task.priority == priority)
    if assigned_to is not None:
        query = query.filter(Task.assigned_to == assigned_to)

    order = Task.created_at.asc() if sort_order == "asc" else Task.created_at.desc()

    return (
        query.order_by(order)
        .offset((page - 1) * limit)
        .limit(limit)
        .all()
    )
    
@router.get("/{task_id}",response_model=ResponseTask)
def get_one_task(task_id:int,db:Session =Depends(get_db),
                current_user:User =Depends(get_current_user)):
    
    task=find_task(db,task_id)
    check_can_work_on(task,current_user)
    return task

@router.put("/{task_id}",response_model=ResponseTask)
def update_task(task_id:int,
                update:UpdateTask,
                db:Session =Depends(get_db),
                current_user:User =Depends(get_current_user)):
    
    task=find_task(db,task_id)
    check_project_access(task.project,current_user)
    project=db.query(Project).filter(Project.id==update.project_id).first()
    if not project:
        raise HTTPException(
            status_code=404,
            detail="project not found")
    check_project_access(project,current_user)
    task.title=update.title
    task.description=update.description
    task.project_id=update.project_id
    task.due_date=update.due_date
    
    db.commit()
    return task

@router.delete("/{task_id}")
def delete_task(task_id:int,
                db:Session =Depends(get_db),
                current_user:User =Depends(get_current_user)):
    task=find_task(db,task_id)
    
    check_project_access(task.project,current_user)
    db.delete(task)
    db.commit()
    return {"message": "dleted successfully"}



@router.patch("/{task_id}/status")
def update_status(task_id:int,
                  update:UpdateStatus,
                  db:Session =Depends(get_db),
                  current_user:User =Depends(get_current_user)):
    task=find_task(db,task_id)
    check_can_work_on(task,current_user)
    task.status=update.status
    
    db.commit()
    return {"message":"successfully updated_status"}

@router.patch("/assign")
def assign_task(assign:AssignTask,
                db:Session =Depends(get_db),
                current_user:User =Depends(get_current_user)):
    task=find_task(db,assign.task_id)
    check_project_access(task.project,current_user)
    user=db.query(User).filter(User.id==assign.user_id).first()
    if not user :
        raise HTTPException(status_code=404,
                            detail="user not found")
    if user.id!=task.project.owner_id and user not in task.project.members:
        raise HTTPException(status_code=400,
                            detail="user is not a member of this project")
    task.assigned_to=assign.user_id
    
    db.commit()
    
    return {"message":"task assigned successfully",
            "task_id":task.id,
            "assigned_to":task.assigned_to}
    
@router.patch("/priority")
def update_priority(data:UpdatePriority,
                    db:Session =Depends(get_db),
                    current_user:User =Depends(get_current_user)):
    task=find_task(db,data.task_id)
    check_project_access(task.project,current_user)
    task.priority=data.priority
    
    db.commit()
    return {"messager":"priority successfully updated"}


# from fastapi import APIRouter,Depends,HTTPException,Query
# from models import Task,Project,User
# from schemas import CreateTask,ResponseTask,UpdateStatus,AssignTask,UpdatePriority,UpdateTask
# from database import get_db
# from sqlalchemy.orm import Session
# from typing import Literal
# from security import get_current_user

# router=APIRouter(prefix="/tasks",tags=["task"])


# @router.post("/")
# def create_task(task:CreateTask,db:Session =Depends(get_db)):
#     project=db.query(Project).filter(Project.id==task.project_id).first()
#     if not project:
#         raise HTTPException (status_code=404,detail="project not found")
#     new_one=Task(title=task.title,
#                  description=task.description,
#                  project_id=task.project_id,
#                 )
    
#     db.add(new_one)
#     db.commit()

#     return {"message":"created successfully"}


# @router.get("/", response_model=list[ResponseTask])
# def get_tasks(
#     status: Literal["pending", "in_progress", "completed"] | None = Query(None),
#     priority: Literal["low", "medium", "high"] | None = Query(None),
#     assigned_to: int | None = Query(None),
#     page: int = Query(1, ge=1),
#     limit: int = Query(5, ge=5, le=100),
#     sort_order: Literal["asc", "desc"] = Query("asc"),
#     db: Session = Depends(get_db),
# ):
#     query = db.query(Task)

#     if status is not None:
#         query = query.filter(Task.status == status)
#     if priority is not None:
#         query = query.filter(Task.priority == priority)
#     if assigned_to is not None:
#         query = query.filter(Task.assigned_to == assigned_to)

#     order = Task.created_at.asc() if sort_order == "asc" else Task.created_at.desc()

#     return (
#         query.order_by(order)
#         .offset((page - 1) * limit)
#         .limit(limit)
#         .all()
#     )
    
# @router.get("/{task_id}",response_model=ResponseTask)
# def get_one_task(task_id:int,db:Session =Depends(get_db)):
    
#     task=db.query(Task).filter(Task.id==task_id).first()
    
#     if not task :
#         raise HTTPException(status_code=404,
#                             detail="task not found")
#     return task

# @router.put("/{task_id}",response_model=ResponseTask)
# def update_task(task_id:int,
#                 update:UpdateTask,
#                 db:Session =Depends(get_db)):
    
#     task=db.query(Task).filter(Task.id==task_id).first()
#     if not task:
#         raise HTTPException (
#             status_code=404,
#             detail="task not found")
#     project=db.query(Project).filter(Project.id==update.project_id).first()
#     if not project:
#         raise HTTPException(
#             status_code=404,
#             detail="project not found")
#     task.title=update.title
#     task.description=update.description
#     task.project_id=update.project_id
    
#     db.commit()
#     return task

# @router.delete("/{task_id}")
# def delete_task(task_id:int,
#                 db:Session =Depends(get_db)):
#     task=db.query(Task).filter(Task.id==task_id).first()
#     if not task:
#         raise HTTPException(status_code=404,
#                             detail="task not fount")
    
#     db.delete(task)
#     db.commit()
#     return {"message": "dleted successfully"}



# @router.patch("/{task_id}/status")
# def update_status(task_id:int,
#                   update:UpdateStatus,
#                   db:Session =Depends(get_db)):
#     task=db.query(Task).filter(Task.id==task_id).first()
#     if not task:
#         raise HTTPException(status_code=404,
#                             detail="task not found")
#     task.status=update.status
    
#     db.commit()
#     return {"message":"successfully updated_status"}

# @router.patch("/assign")
# def assign_task(assign:AssignTask,
#                 db:Session =Depends(get_db)):
#     task=db.query(Task).filter(Task.id==assign.task_id).first()
#     if not task:
#         raise HTTPException(status_code=404,
#                             detail="task not fount")
#     user=db.query(User).filter(User.id==assign.user_id).first()
#     if not user :
#         raise HTTPException(status_code=404,
#                             detail="user not found")
#     task.assigned_to=assign.user_id
    
#     db.commit()
    
#     return {"message":"task assigned successfully",
#             "task_id":task.id,
#             "assigned_to":task.assigned_to}
    
# @router.patch("/priority")
# def update_priority(data:UpdatePriority,
#                     db:Session =Depends(get_db)):
#     task=db.query(Task).filter(Task.id==data.task_id).first()
#     if not task:
#         raise HTTPException(status_code=404,
#                             detail="task not found")
#     task.priority=data.priority
    
#     db.commit()
#     return {"messager":"priority successfully updated"}