from sqlalchemy import Column, Integer, String, ForeignKey
from sqlalchemy.orm import relationship
from app.database import Base

class Utility(Base):
    __tablename__ = "utility"

    year = Column(Integer, primary_key=True)
    month = Column(Integer, primary_key=True)
    room_id = Column(String(5), ForeignKey("rooms.room_id"), primary_key=True)
    num_electricity_old = Column(Integer, nullable=False)
    num_electricity_new = Column(Integer, nullable=False)
    num_water_old = Column(Integer, nullable=False)
    num_water_new = Column(Integer, nullable=False)

    rooms = relationship("Rooms", back_populates="utilities")
