from app.database import Base
from sqlalchemy import Column, Integer, String, Float, Boolean

class ViewFee(Base):
    __tablename__ = "view_fee"
    __table_args__ = {"extend_existing": True}

    room_id = Column(String, primary_key=True)
    year = Column(Integer, primary_key=True)
    month = Column(Integer, primary_key=True)

    electricity_used = Column(Float, nullable=False)
    water_used = Column(Float, nullable=False)
    room_fee = Column(Float, nullable=False)
    electricity_fee = Column(Float, nullable=False)
    water_fee = Column(Float, nullable=False)
    total_fee = Column(Float, nullable=False)
    is_paid = Column(Boolean, default=False)
