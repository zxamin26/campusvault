from pydantic import BaseModel,EmailStr
from datetime import datetime

class StudentSignup(BaseModel):
    rollno: str
    password: str
    semester: int
    
class ShowStudent(BaseModel):
    id: int
    rollno: str
    semester: int