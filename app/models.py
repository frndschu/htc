from sqlalchemy import Column, Integer, String, DateTime
from sqlalchemy.sql import func
from .database import Base

class Video(Base):
        __tablename__ = "videos"

        id = Column(Integer, primary_key=True, index=True)
        title = Column(String, index=True)
        comment = Column(String)
        tags = Column(String, index=True)
        file_path = Column(String)
        doc_link = Column(String, nullable=True)
        created_at = Column(DateTime(timezone=True), server_default=func.now())
