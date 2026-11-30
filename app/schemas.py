from pydantic import BaseModel,ConfigDict,Field
from datetime import datetime,date
from typing import Literal,Annotated

class StudentSignup(BaseModel):
    rollno: str
    password: str
    semester: Annotated[int, Field(ge=1,le=8)]
    
class ShowStudent(BaseModel):
    id: int
    rollno: str
    semester: int

    model_config = ConfigDict(from_attributes=True)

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

class ShowApplicant(BaseModel):

    id: int
    status: str
    created_at: datetime
    student: ShowStudent

    model_config = ConfigDict(from_attributes=True)

class ApplicationStatus(BaseModel):
    status: Literal["pending", "accepted", "rejected"]

class ShowApplication(BaseModel):

    status: str
    id: int
    project_id: int
    student: ShowStudent
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)