from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

# Database Connection
from src.utils.db import Base, engine

# Task Routes Includes
from src.tasks.router import task_routes

# Auth Routes Includes
from src.users.router import user_routes

# Auth Middleware
from src.utils.helpers import AuthMiddleware

Base.metadata.create_all(engine)

app = FastAPI(
    title="Task Management web application",
    description="API for managing tasks with cookie and bearer token authentication",
    version="1.0.0",
    swagger_ui_parameters={
        "syntaxHighlight.theme": "monokai",
        "layout": "BaseLayout",
        "filter": True,
        "tryItOutEnabled": True,
        "onComplete": "Ok"
    },
)

origins = ["http://127.0.0.1:5173", "http://localhost:5173","http://127.0.0.1:8000", "http://localhost:8000/"]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
    expose_headers=["*"],
)

app.add_middleware(AuthMiddleware)

app.include_router(user_routes)
app.include_router(task_routes)
