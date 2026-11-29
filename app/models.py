from sqlalchemy import String,Boolean,Column,Integer,ForeignKey,UniqueConstraint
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
    semester = Column(Integer,nullable=False)

class Faculty(Base):
    __tablename__ = 'faculty'

    id = Column(Integer,nullable=False,primary_key=True)
    email = Column(String,nullable=False,unique=True)
    password = Column(String,nullable=False)
    name = Column(String,nullable=False)

class Project(Base):
    __tablename__ = 'projects'

    id = Column(Integer,nullable=False,primary_key=True)
    faculty_id = Column(Integer,ForeignKey('faculty.id',ondelete='CASCADE'),nullable=False)
    title = Column(String,nullable=False)
    description = Column(String,nullable=False)
    requirements = Column(String,nullable=False)
    semester = Column(Integer,nullable=False)
    deadline = Column(TIMESTAMP(timezone=True),nullable=False)
    created_at = Column(TIMESTAMP(timezone=True),nullable=False,server_default=text('now()'))

    faculty = Relationship('Faculty')

class Application(Base):
    __tablename__ = 'applications'
    __table_args__ = (UniqueConstraint('student_id','project_id'),)

    id = Column(Integer,nullable=False,primary_key=True)
    student_id = Column(Integer, ForeignKey('students.id', ondelete='CASCADE'),nullable=False)
    project_id = Column(Integer, ForeignKey('projects.id',ondelete="CASCADE"),nullable=False)
    status = Column(String,nullable=False,server_default='pending')
    created_at = Column(TIMESTAMP(timezone=True),nullable=False,server_default=text('now()'))

    student = Relationship('Student')
    project = Relationship('Project')