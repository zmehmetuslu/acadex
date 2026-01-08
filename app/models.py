from sqlalchemy import Column, Integer, String, Text, ForeignKey, DateTime
from sqlalchemy.orm import relationship
from datetime import datetime
from .db import Base

class User(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True)
    name = Column(String(120), nullable=False)
    email = Column(String(200), unique=True, index=True, nullable=False)
    password_hash = Column(String(255), nullable=False)
    role = Column(String(20), nullable=False)  # student | researcher
    created_at = Column(DateTime, default=datetime.utcnow)

class Publication(Base):
    __tablename__ = "publications"
    id = Column(Integer, primary_key=True)
    title = Column(String(300), nullable=False)
    year = Column(Integer, nullable=True)
    summary = Column(Text, nullable=True)
    owner_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)

class Project(Base):
    __tablename__ = "projects"
    id = Column(Integer, primary_key=True)
    title = Column(String(300), nullable=False)
    summary = Column(Text, nullable=True)  # “bu proje ne hakkında / ne yaptık”
    owner_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)

class Thesis(Base):
    __tablename__ = "theses"
    id = Column(Integer, primary_key=True)
    title = Column(String(300), nullable=False)
    author_name = Column(String(200), nullable=True)
    year = Column(Integer, nullable=True)
    summary = Column(Text, nullable=True)
    owner_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)
