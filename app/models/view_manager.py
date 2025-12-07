from app.database import Base
from sqlalchemy import Column, Integer, String

class ViewManager(Base):
    __tablename__ = "view_manager"
    __table_args__ = {"extend_existing": True}

    account_id = Column(Integer, primary_key=True)
    fullname = Column(String)
    phone = Column(String)
    email = Column(String)
    # area_in_charge = Column(String)
