from sqlalchemy import Column, String, Float, Integer
from sqlalchemy.orm import relationship
from app.database import Base

class Rooms(Base):
    __tablename__ = "rooms"

    room_id = Column(String(4), primary_key=True)
    room_type = Column(String(10), nullable=False)
    price_per_month = Column(Float, nullable=False)
    max_people = Column(Integer, nullable=False)
    current_people = Column(Integer, nullable=False)

    rentals = relationship("RentalInformation", back_populates="rooms")
    utilities = relationship("Utility", cascade="all, delete-orphan",back_populates="rooms")
