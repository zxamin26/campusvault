from pydantic import BaseModel,ConfigDict,Field,EmailStr
from datetime import datetime,date
from typing import Literal,Annotated

class StudentSignup(BaseModel):
    rollno: str
    password: Annotated[str, Field(min_length=5)]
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

class ShowProject(CreateProject):

    id: int
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)

class ShowApplicant(BaseModel):

    id: int
    status: str
    created_at: datetime
    student: ShowStudent

    model_config = ConfigDict(from_attributes=True)

class PendingStatus(BaseModel):
    status: Literal["pending", "accepted", "rejected"]

class ShowApplication(BaseModel):

    status: str
    id: int
    project_id: int
    student: ShowStudent
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)

class ShowAdmin(BaseModel):

    id: int
    email: EmailStr
    name: str

class FacultySignup(BaseModel):

    name: str
    email: EmailStr
    password: Annotated[str, Field(min_length=5)]

class ShowFaculty(BaseModel):

    id: int
    name: str
    email: EmailStr
    status: Literal["pending", "accepted", "rejected"]
    reviewed_by: int | None = None
    reviewed_at: datetime | None = None

    model_config = ConfigDict(from_attributes=True)