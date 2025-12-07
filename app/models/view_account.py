from app.database import Base
from sqlalchemy import Column, Integer, String

class ViewAccount(Base):
    __tablename__ = "view_account"
    __table_args__ = {"extend_existing": True}

    account_id = Column(Integer, primary_key=True)
    username = Column(String)
    fullname = Column(String)
    phone = Column(String)
