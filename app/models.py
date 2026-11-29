from sqlalchemy import String,Boolean,Column,Integer
from sqlalchemy.sql.sqltypes import TIMESTAMP
from sqlalchemy.sql.expression import text
from sqlalchemy.orm import Relationship,DeclarativeBase

class Base(DeclarativeBase):
    pass

class Student(Base):
    __tablename__ = 'students'

    id = Column(Integer,primary_key=True,nullable=False)
    rollno = Column(String,nullable=False,unique=True)
    password = Column(String,nullable=False)