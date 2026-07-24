
from src.tasks.dtos import TaskSchema
from sqlalchemy.orm import Session
from src.tasks.models import TaskModel
from fastapi import HTTPException

def create_task(body:TaskSchema, db:Session):
    data = body.model_dump()
    new_task = TaskModel(
        title = data["title"],
        description = data["description"],
    )
    db.add(new_task)
    db.commit()
    db.refresh(new_task)
    
    return new_task
    # return {
    #     "message": "Task Cretaed successfully",
    #     "data": new_task
    # }


def get_tasks(db:Session):
    tasks = db.query(TaskModel).all()
    return tasks
    # return {
    #     "status": 200,
    #     "message": "List of Tasks",
    #     "data": tasks
    # }


def get_one_task(task_id:int, db):
    one_task = db.query(TaskModel).get(task_id)
    if not one_task:
        raise HTTPException(404, detail="Task Id is incorrect")
    
    return one_task
    # return {
    #     "status": 200,
    #     "message": "Task fetch Successfully",
    #     "data": one_task
    # }


def update_task(body:TaskSchema, task_id:int, db:Session):
    one_task = db.query(TaskModel).get(task_id)
    if not one_task:
        raise HTTPException(404, detail="Task id is incorrect")
    
    request = body.model_dump()
    for field, value in request.items():
        setattr(one_task, field, value)
    
    db.add(one_task)
    db.commit()
    db.refresh(one_task)
    
    return one_task
    # return {
    #     "status": 200,
    #     "message": "Task Updated successfully",
    #     "data": one_task
    # }

def delete_task(task_id:int, db):
    one_task = db.query(TaskModel).get(task_id)
    if not one_task:
        raise HTTPException(404, detail="Task id is incorrect")
    
    db.delete(one_task)
    db.commit()

    return None
    # return {
    #     "status": 204,
    #     "message": "Task deleted successfully",
    # }
