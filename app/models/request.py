from sqlalchemy import Column, Integer, String, Text, Boolean, DateTime, ForeignKey, func
from app.database import Base  

class Request_Student(Base):
    __tablename__ = "request"

    request_id = Column(Integer, primary_key=True, autoincrement=True)
    account_id = Column(Integer, ForeignKey("account.account_id"), nullable=False)
    room_id = Column(String(10), ForeignKey("rooms.room_id"), nullable=False)
    message = Column(Text, nullable=False)
    status = Column(Boolean, default=False, nullable=False)  
    created_at = Column(DateTime, server_default=func.now(), nullable=False)
