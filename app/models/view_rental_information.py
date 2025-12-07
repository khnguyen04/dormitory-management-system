from app.database import Base
from sqlalchemy import Column, Integer, String, Date

class ViewRentalInformation(Base):
    __tablename__ = "view_rental_information"
    __table_args__ = {"extend_existing": True}

    account_id = Column(Integer, primary_key=True)
    username = Column(String)
    fullname = Column(String)
    email = Column(String)
    room_id = Column(String)
    price_per_month = Column(Integer)
    room_rental_date = Column(Date)
