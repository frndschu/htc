from sqlalchemy import Column, Integer, String, DateTime, Enum
from sqlalchemy.sql import func
from .database import Base
import enum

# Enum for fixed status options
class VideoStatus(enum.Enum):
    pending = "pending"
    active = "active"
    reported = "reported"

class Video(Base):
        __tablename__ = "videos"

        id = Column(Integer, primary_key=True, index=True)
        title = Column(String, index=True)
        comment = Column(String)
        tags = Column(String, index=True)
        file_path = Column(String)
        doc_link = Column(String, nullable=True)
        created_at = Column(DateTime(timezone=True), server_default=func.now())

        # New fields for content control
        status = Column(String, default="active")  # active / reported / reviewed
        reported_by = Column(String, nullable=True)
        reported_at = Column(DateTime(timezone=True), nullable=True)