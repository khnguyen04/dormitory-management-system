from app.database import Base
from sqlalchemy import Column, Integer, String, Date

class ViewInformation(Base):
    __tablename__ = "view_information"
    __table_args__ = {"extend_existing": True}

    room_id = Column(String, primary_key=True)
    price_per_month = Column(Integer)
    room_type = Column(String)
    max_people = Column(Integer)
    current_people = Column(Integer)

    account_id = Column(Integer, primary_key=True)
    username = Column(String)
    fullname = Column(String)
    phone = Column(String)
    email = Column(String)
    gender = Column(String)
    room_rental_date = Column(Date)
