from fastapi import FastAPI
# from database import Base,engine

from routers.project import router as project_router
from routers.task import router as task_router
from routers.auth import router as auth_router
app=FastAPI()

# Base.metadata.create_all(bind=engine)

app.include_router(project_router)
app.include_router(task_router)
app.include_router(auth_router)