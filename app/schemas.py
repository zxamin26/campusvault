from pydantic import BaseModel,EmailStr
from datetime import datetime

class StudentSignup(BaseModel):
    rollno: str
    password: str
    
class ShowStudent(BaseModel):
    id: int
    rollno: str