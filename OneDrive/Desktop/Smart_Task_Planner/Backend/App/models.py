from sqlalchemy import Column, Integer, String, Text
from database import Base

class TaskPlanDB(Base):
    __tablename__ = "plans"
    id = Column(Integer, primary_key=True, index=True)
    goal = Column(String, index=True)
    plan_json = Column(Text)
