from fastapi import FastAPI

# Database Connection
from src.utils.db import Base, engine

# Task Routes Includes
from src.tasks.router import task_routes

# Auth Routes Includes
from src.users.router import user_routes

Base.metadata.create_all(engine)

app = FastAPI(title="Task Management web application")
app.include_router(task_routes)
app.include_router(user_routes)


# This is another application without database update

# class Todo(BaseModel):
#     id: int
#     name: str
#     completed: bool

# todos = []
# users = []

# # Registor 
# @app.post("/api/auth/register")
# def register_user(name:str, username:str, password:str, confirm_password:str):
#     users.append(name, username, password, confirm_password)
#     return {
#         "message": "Todo List",
#         "data": users
#     }

# # Get All Records
# @app.get("/")
# def get_all_todos():
#     return {
#         "message": "Todo List",
#         "data": todos
#     }

# # Add Todo
# @app.post("/todo")
# def create_todo(todo:Todo):
#     todos.append(todo)
#     return {
#         "message": "Record Created",
#         "data": todo
#     }

# # Edit Todo
# @app.get("/todo/{todo_id}")
# def get_todo(todo_id:int):
#     for todo in todos:
#         if todo.id == todo_id:
#             return {
#                 "message": "Record found",
#                 "data": todo
#             }
#     return {
#         "message": "No record found!",
#         "data": None
#     }


# # Update Todo
# @app.put("/todo/{todo_id}")
# def create_todo(todo_id:int, updated_todo:Todo):
#     for index, todo in enumerate(todos):
#         if todo.id == todo_id:
#             todos[index] = updated_todo
#             return {
#                 "message": "Record updated",
#                 "data": updated_todo
#             }
#     return {
#         "message": "No record found!",
#         "data": None
#     }


# #Delete record
# @app.delete("/todo/{todo_id}")
# def delete_todo(todo_id:int):
#     for index, todo in enumerate(todos):
#         if todo.id == todo_id:
#             todos.pop(index)
#         return {
#             "message": "Record deleted",
#             "data": None
#         }
#     return {
#         "message": "Not record found!",
#         "data": None
#     }