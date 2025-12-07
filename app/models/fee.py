from sqlalchemy import Column, String, Integer, Float, ForeignKey, Boolean
from app.database import Base

class Fee(Base):
    __tablename__ = "fee"

    room_id = Column(String(5), ForeignKey("rooms.room_id"), primary_key=True)
    year = Column(Integer, primary_key=True)
    month = Column(Integer, primary_key=True)

    electricity_used =  Column(Float, nullable=False)
    water_used = Column(Float, nullable=False)
    room_fee = Column(Float, nullable=False)
    electricity_fee = Column(Float, nullable=False)
    water_fee = Column(Float, nullable=False)
    total_fee = Column(Float, nullable=False)
    is_paid = Column(Boolean, default=False)