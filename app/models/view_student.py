from app.database import Base
from sqlalchemy import Column, Integer, String

class ViewStudent(Base):
    __tablename__ = "view_student"
    __table_args__ = {"extend_existing": True}

    account_id = Column(Integer, primary_key=True)
    username = Column(String)
    fullname = Column(String)
    phone = Column(String)
    email = Column(String)
    class_name = Column(String)
    gender = Column(String)
    balance = Column(Integer)
