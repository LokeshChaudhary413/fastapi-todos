
from src.tasks.dtos import TaskSchema, TaskResponseSchema
from src.utils.schemas import SuccessResponseSchema, PaginatedResponseSchema, MetaSchema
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
    
    return SuccessResponseSchema[TaskResponseSchema](
        message="Task created successfully",
        data=new_task
    )

def get_tasks(db:Session, user:UserModel, page: int = 1, limit: int = 5):
    offset = (page - 1) * limit
    total = db.query(TaskModel).filter(TaskModel.user_id == user.id).count()
    tasks = db.query(TaskModel).filter(TaskModel.user_id == user.id).order_by(desc(TaskModel.id)).offset(offset).limit(limit).all()
    pages = (total + limit - 1) // limit if limit > 0 else 1
    return PaginatedResponseSchema[TaskResponseSchema](
        message="Tasks fetched successfully",
        data=tasks,
        meta=MetaSchema(page=page, limit=limit, total=total, pages=pages)
    )

def get_one_task(task_id:int, db:Session, user:UserModel):
    one_task = db.query(TaskModel).get(task_id)
    if not one_task:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Task Id is incorrect")

    if one_task.user_id != user.id:
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Unauthorized edit")
    
    return SuccessResponseSchema[TaskResponseSchema](
        message="Task fetched successfully",
        data=one_task
    )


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
    
    return SuccessResponseSchema[TaskResponseSchema](
        message="Task updated successfully",
        data=one_task
    )

def delete_task(task_id:int, db:Session, user:UserModel):
    one_task = db.query(TaskModel).get(task_id)
    if not one_task:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Task id is incorrect")

    if one_task.user_id != user.id:
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Unauthorized delete")
    
    db.delete(one_task)
    db.commit()

    return None
    
