from pydantic import BaseModel,ConfigDict
from datetime import datetime,date

class StudentSignup(BaseModel):
    rollno: str
    password: str
    semester: int
    
class ShowStudent(BaseModel):
    id: int
    rollno: str
    semester: int

class CreateProject(BaseModel):

    title: str
    description: str
    requirements: str
    semester: int
    deadline: date

class ShowProject(BaseModel):

    id: int
    created_at: datetime
    project: CreateProject

    model_config = ConfigDict(from_attributes=True)
