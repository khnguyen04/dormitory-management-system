from sqlalchemy import Column, Integer, String, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from datetime import datetime
from app.database import Base

class RentalInformation(Base):
    __tablename__ = "rental_information"

    account_id = Column(Integer, ForeignKey("student.account_id"), primary_key=True)
    room_id = Column(String(5), ForeignKey("rooms.room_id"))
    room_rental_date = Column(DateTime, default=datetime.now())

    student = relationship("Student", back_populates="rentals")
    rooms = relationship("Rooms", back_populates="rentals")
