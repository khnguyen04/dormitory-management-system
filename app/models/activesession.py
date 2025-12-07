from sqlalchemy import Column, String, Integer, ForeignKey
from app.database import Base


class ActiveSession(Base):
    __tablename__ = "active_sessions"
    id = Column(Integer, primary_key=True)
    account_id = Column(Integer, ForeignKey("account.account_id"), unique=True)
    access_token = Column(String, unique=True, nullable=False)
