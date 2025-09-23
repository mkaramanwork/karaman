from sqlalchemy import Column, Integer, String, Text, Boolean, DateTime, ForeignKey
from sqlalchemy.orm import declarative_base, relationship
from datetime import datetime

Base = declarative_base()

class Role(Base):
    __tablename__ = "roles"
    id = Column(Integer, primary_key=True)
    name = Column(String(50), unique=True)

    users = relationship("User", back_populates="role")  # ← bu satır eksikti

class User(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True)
    username = Column(String(50), unique=True)
    password = Column(String(100))
    role_id = Column(Integer, ForeignKey("roles.id"))

    role = relationship("Role", back_populates="users")
    assignments = relationship("ExamAssignment", back_populates="user")  # ← bu satır eksikti



class Category(Base):
    __tablename__ = "categories"
    id = Column(Integer, primary_key=True)
    name = Column(String(100), unique=True)

    questions = relationship("Question", back_populates="category")
    exams = relationship("Exam", back_populates="category")  # ← bu satır eksikti

class Question(Base):
    __tablename__ = "questions"

    id = Column(Integer, primary_key=True)
    question_text = Column(Text, nullable=False)
    option_a = Column(String(255), nullable=False)
    option_b = Column(String(255), nullable=False)
    option_c = Column(String(255), nullable=False)
    option_d = Column(String(255), nullable=False)
    correct_option = Column(String(1), nullable=False)
    difficulty = Column(String(20), nullable=False)
    category_id = Column(Integer, ForeignKey("categories.id"), nullable=False)

    category = relationship("Category", back_populates="questions")

class Option(Base):
    __tablename__ = 'options'
    id = Column(Integer, primary_key=True)
    question_id = Column(Integer, ForeignKey('questions.id'))
    option_text = Column(String(255), nullable=False)
    question = relationship("Question")

class Exam(Base):
    __tablename__ = "exams"
    id = Column(Integer, primary_key=True)
    title = Column(String(200))
    category_id = Column(Integer, ForeignKey("categories.id"))
    question_count = Column(Integer)
    created_by = Column(Integer, ForeignKey("users.id"))

    category = relationship("Category", back_populates="exams")
    questions = relationship("ExamQuestion", back_populates="exam")
    assignments = relationship("ExamAssignment", back_populates="exam")  # ← bu satır eksikti


class ExamQuestion(Base):
    __tablename__ = 'exam_questions'
    id = Column(Integer, primary_key=True)
    exam_id = Column(Integer, ForeignKey('exams.id'))
    question_id = Column(Integer, ForeignKey('questions.id'))
    exam = relationship("Exam")
    question = relationship("Question")

class ExamAssignment(Base):
    __tablename__ = "exam_assignments"

    id = Column(Integer, primary_key=True)
    exam_id = Column(Integer, ForeignKey("exams.id"))
    user_id = Column(Integer, ForeignKey("users.id"))  # ← dikkat!
    assigned_at = Column(DateTime, default=datetime.utcnow)
    completed = Column(Boolean, default=False)

    exam = relationship("Exam", back_populates="assignments")
    user = relationship("User", back_populates="assignments")


class Answer(Base):
    __tablename__ = 'answers'
    id = Column(Integer, primary_key=True)
    assignment_id = Column(Integer, ForeignKey('exam_assignments.id'))
    question_id = Column(Integer, ForeignKey('questions.id'))
    selected_option = Column(String(255))
    is_correct = Column(Boolean)
    assignment = relationship("ExamAssignment")
    question = relationship("Question")

class Result(Base):
    __tablename__ = 'results'
    id = Column(Integer, primary_key=True)
    assignment_id = Column(Integer, ForeignKey('exam_assignments.id'))
    score = Column(Integer)
    passed = Column(Boolean)
    completed_at = Column(DateTime)
    assignment = relationship("ExamAssignment")

class Log(Base):
    __tablename__ = 'logs'
    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey('users.id'))
    action = Column(String(100))
    module = Column(String(100))
    record_id = Column(Integer)
    timestamp = Column(DateTime, default=datetime.utcnow)
    details = Column(Text)
    user = relationship("User")


class AssignedExam(Base):
    __tablename__ = "assigned_exams"

    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    category_id = Column(Integer, ForeignKey("categories.id"))
    assigned_at = Column(DateTime, default=datetime.utcnow)
    status = Column(String(20), default="bekliyor")  # ← düzeltildi

    user = relationship("User", backref="assigned_exams")
    category = relationship("Category", backref="assigned_exams")

class UserAnswer(Base):
    __tablename__ = "user_answers"
    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    question_id = Column(Integer, ForeignKey("questions.id"))
    selected_option = Column(String(1))
    is_correct = Column(Boolean)
    exam_id = Column(Integer, ForeignKey("exams.id"))
    assignment_id = Column(Integer, ForeignKey("exam_assignments.id"))


