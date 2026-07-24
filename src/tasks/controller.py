
from src.tasks.dtos import TaskSchema
from sqlalchemy.orm import Session
from src.tasks.models import TaskModel
from src.users.models import UserModel
from fastapi import HTTPException, status
from sqlalchemy import desc

def create_task(body:TaskSchema, db:Session, user:UserModel):
    data = body.model_dump()
    print(f"User details: {user}")
    new_task = TaskModel(
        title = data["title"],
        description = data["description"],
        user_id = user.id,
    )
    db.add(new_task)
    db.commit()
    db.refresh(new_task)
    
    return new_task

def get_tasks(db:Session, user:UserModel):
    tasks = db.query(TaskModel).filter(TaskModel.user_id == user.id).order_by(desc(TaskModel.id)).all()

    return tasks

def get_one_task(task_id:int, db:Session, user:UserModel):
    one_task = db.query(TaskModel).get(task_id)
    if not one_task:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Task Id is incorrect")

    if one_task.user_id != user.id:
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Unauthorized edit")
    
    return one_task


def update_task(body:TaskSchema, task_id:int, db:Session, user:UserModel):
    one_task = db.query(TaskModel).get(task_id)
    if not one_task:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Task id is incorrect")

    if one_task.user_id != user.id:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Unauthorized update")
    
    request = body.model_dump()
    for field, value in request.items():
        setattr(one_task, field, value)
    
    db.add(one_task)
    db.commit()
    db.refresh(one_task)
    
    return one_task

def delete_task(task_id:int, db:Session, user:UserModel):
    one_task = db.query(TaskModel).get(task_id)
    if not one_task:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Task id is incorrect")

    if one_task.user_id != user.id:
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Unauthorized delete")
    
    db.delete(one_task)
    db.commit()

    return None
    
