from sqlalchemy import Column, Integer
from app.database import Base

class ViewDashboardSummary(Base):
    __tablename__ = "dashboard_summary"
    total_student = Column(Integer, primary_key=True)
    total_room = Column(Integer)
    total_room_empty = Column(Integer)
    total_request = Column(Integer)
    total_unpaid_this_month = Column(Integer)
