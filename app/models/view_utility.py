from app.database import Base
from sqlalchemy import Column, Integer, String

class ViewUtility(Base):
    __tablename__ = "view_utility"
    __table_args__ = {"extend_existing": True}

    year = Column(Integer, primary_key=True)
    month = Column(Integer, primary_key=True)
    room_id = Column(String, primary_key=True)
    num_electricity_old = Column(Integer)
    num_electricity_new = Column(Integer)
    num_water_old = Column(Integer)
    num_water_new = Column(Integer)
