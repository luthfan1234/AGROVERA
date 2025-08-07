from sqlalchemy import Column, Integer, String, Text, DateTime
from sqlalchemy.sql import func
from app.core.database import Base

class ChatHistory(Base):
    __tablename__ = "chat_history"

    id = Column(Integer, primary_key=True, index=True)
    role = Column(String(50), nullable=False)  # user atau bot
    message = Column(Text, nullable=False)  # Gunakan Text agar bisa panjang
    timestamp = Column(DateTime(timezone=True), server_default=func.now())
