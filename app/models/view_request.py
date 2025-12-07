from app.database import Base
from sqlalchemy import Column, Integer, String, DateTime, Text, Boolean

class ViewRequest(Base):
    __tablename__ = "view_request"
    __table_args__ = {"extend_existing": True}

    request_id = Column(Integer, primary_key=True)
    account_id = Column(Integer)
    fullname = Column(String)
    room_id = Column(String)
    message = Column(Text)
    status = Column(Boolean)  
    created_at = Column(DateTime)
