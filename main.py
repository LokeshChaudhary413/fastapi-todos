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
