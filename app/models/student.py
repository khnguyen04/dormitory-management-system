from sqlalchemy import Column, Integer, String, Enum, Float, ForeignKey
from sqlalchemy.orm import relationship
from app.database import Base

class Student(Base):
    __tablename__ = "student"

    account_id = Column(Integer, ForeignKey("account.account_id"), primary_key=True)
    class_name = Column(String(10), nullable=False)
    gender = Column(Enum('male', 'female', name="gender_enum"), nullable=False)
    balance = Column(Float, nullable=False)

    account = relationship("Account", back_populates="student")
    rentals = relationship("RentalInformation", back_populates="student")
