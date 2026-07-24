from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session
from src.tasks import controller
from src.tasks.dtos import TaskSchema, TaskResponseSchema
from src.utils.db import get_db
from typing import List
from src.users.models import UserModel
from src.utils.helpers import is_authenticated


task_routes = APIRouter(prefix="/task")


@task_routes.post("/create", response_model=TaskResponseSchema, status_code=status.HTTP_201_CREATED)
def create_task(body:TaskSchema, db:Session=Depends(get_db), user:UserModel=Depends(is_authenticated)):
    return controller.create_task(body, db, user)

@task_routes.get("/list", response_model=List[TaskResponseSchema], status_code=status.HTTP_200_OK)
def get_tasks(db=Depends(get_db), user:UserModel=Depends(is_authenticated)):
    return controller.get_tasks(db, user)

@task_routes.get("/edit/{task_id}", response_model=TaskResponseSchema, status_code=status.HTTP_200_OK)
def get_one_task(task_id:int, db=Depends(get_db), user:UserModel=Depends(is_authenticated)):
    return controller.get_one_task(task_id, db, user)

@task_routes.put("/update/{task_id}", response_model=TaskResponseSchema, status_code=status.HTTP_201_CREATED)
def update_task(body:TaskSchema, task_id:int, db=Depends(get_db), user:UserModel=Depends(is_authenticated)):
    return controller.update_task(body, task_id, db, user)

@task_routes.delete("/delete/{task_id}", response_model=None, status_code=status.HTTP_204_NO_CONTENT)
def delete_task(task_id:int, db=Depends(get_db), user:UserModel=Depends(is_authenticated)):
    return controller.delete_task(task_id, db, user)
