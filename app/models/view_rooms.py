from app.database import Base
from sqlalchemy import Column, Integer, String

class ViewRooms(Base):
    __tablename__ = "view_rooms"
    __table_args__ = {"extend_existing": True}

    room_id = Column(String, primary_key=True)
    room_type = Column(String)
    price_per_month = Column(Integer)
    max_people = Column(Integer)
    current_people = Column(Integer)
