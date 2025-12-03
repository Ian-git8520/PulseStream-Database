from datetime import datetime
from sqlalchemy import Column, Integer, String, Text, DateTime, ForeignKey
from sqlalchemy.orm import declarative_base, relationship

Base = declarative_base()

class User(Base):
    __tablename__ = "users"
    user_id = Column(Integer, primary_key=True, autoincrement=True)
    full_name = Column(String, nullable=False, unique=True)
    email = Column(String, nullable=False, unique=True)
    password = Column(String, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)

    # relationships
    profile = relationship("Profile", back_populates="user", uselist=False)
    incidents = relationship("Incident", back_populates="user", cascade="all, delete-orphan")

    def __repr__(self):
        return f"<User(id={self.user_id}, full_name={self.full_name})>"

class Profile(Base):
    __tablename__ = "profile"
    id = Column(Integer, primary_key=True, autoincrement=True)
    username = Column(String, nullable=False)
    role = Column(String)
    created_at = Column(DateTime, default=datetime.utcnow)
    user_id = Column(Integer, ForeignKey("users.user_id"), nullable=False, unique=True)

    user = relationship("User", back_populates="profile")

    def __repr__(self):
        return f"<Profile(id={self.id}, username={self.username}, role={self.role})>"

class Location(Base):
    __tablename__ = "location"
    id = Column(Integer, primary_key=True, autoincrement=True)
    city = Column(String, nullable=False)
    region = Column(String)
    created_at = Column(DateTime, default=datetime.utcnow)

    incidents = relationship("Incident", back_populates="location", cascade="all, delete-orphan")

    def __repr__(self):
        return f"<Location(id={self.id}, city={self.city})>"

class Incident(Base):
    __tablename__ = "incidents"
    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer, ForeignKey("users.user_id"), nullable=False)
    type = Column(String, nullable=False)
    location_id = Column(Integer, ForeignKey("location.id"), nullable=True)
    description = Column(Text)
    datetime = Column(DateTime, default=datetime.utcnow)
    status = Column(String)
    likes = Column(Integer, default=0)

    user = relationship("User", back_populates="incidents")
    location = relationship("Location", back_populates="incidents")
    comments = relationship("Comment", back_populates="incident", cascade="all, delete-orphan")
    attachments = relationship("Attachment", back_populates="incident", cascade="all, delete-orphan")

    def __repr__(self):
        return f"<Incident(id={self.id}, type={self.type}, user_id={self.user_id})>"

class Attachment(Base):
    __tablename__ = "attachments"
    id = Column(Integer, primary_key=True, autoincrement=True)
    incident_id = Column(Integer, ForeignKey("incidents.id"), nullable=False)
    file_type = Column(String)
    file_path = Column(String, nullable=False)
    uploaded_at = Column(DateTime, default=datetime.utcnow)

    incident = relationship("Incident", back_populates="attachments")

    def __repr__(self):
        return f"<Attachment(id={self.id}, path={self.file_path})>"

class Comment(Base):
    __tablename__ = "comments"
    id = Column(Integer, primary_key=True, autoincrement=True)
    title = Column(String)
    incident_id = Column(Integer, ForeignKey("incidents.id"), nullable=False)
    status = Column(String, default="visible")
    created_at = Column(DateTime, default=datetime.utcnow)

    incident = relationship("Incident", back_populates="comments")

    def __repr__(self):
        return f"<Comment(id={self.id}, title={self.title})>"
