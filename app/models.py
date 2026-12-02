from sqlalchemy import String,Column,Integer,ForeignKey,UniqueConstraint,CheckConstraint
from sqlalchemy.sql.sqltypes import TIMESTAMP
from sqlalchemy.sql.expression import text
from sqlalchemy.orm import Relationship,DeclarativeBase

class Base(DeclarativeBase):
    pass

class Admin(Base):
    __tablename__ = 'admin'

    id = Column(Integer,nullable=False,primary_key=True)
    name = Column(String,nullable=False)
    email = Column(String,nullable=False,unique=True)
    password = Column(String,nullable=False)
    created_at = Column(TIMESTAMP(timezone=True),nullable=False,server_default=text('now()'))
class Student(Base):
    __tablename__ = 'students'

    id = Column(Integer,primary_key=True,nullable=False)
    rollno = Column(String,nullable=False,unique=True)
    password = Column(String,nullable=False)
    semester = Column(Integer,nullable=False)

class Faculty(Base):
    __tablename__ = 'faculty'
    __table_args__ = (CheckConstraint("status IN ('pending', 'accepted', 'rejected')",name="valid_faculty_status"),)

    id = Column(Integer,nullable=False,primary_key=True)
    email = Column(String,nullable=False,unique=True)
    password = Column(String,nullable=False)
    name = Column(String,nullable=False)
    status = Column(String,nullable=False,server_default='pending')
    reviewed_by = Column(Integer,ForeignKey('admin.id',ondelete='SET NULL'),nullable=True)
    reviewed_at = Column(TIMESTAMP(timezone=True),nullable=True)

    admin = Relationship('Admin')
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

