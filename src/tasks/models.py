from sqlalchemy import Column, Integer, String, Boolean, ForeignKey
from src.utils.db import Base

class TaskModel(Base):
    __tablename__ = "tasks"

    id = Column(Integer, primary_key=True)
    title = Column(String)
    description = Column(String)
    is_completed = Column(Boolean, default=True)

    user_id = Column(ForeignKey("users.id", ondelete="CASCADE"))
