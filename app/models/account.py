from sqlalchemy import Column, Integer, String, Boolean, Enum
from sqlalchemy.orm import relationship
from app.database import Base

class Account(Base):
    __tablename__ = "account"

    account_id = Column(Integer, primary_key=True, index=True)
    username = Column(String(100), nullable=False, unique=True)
    password_hash = Column(String(255), nullable=False)
    fullname = Column(String(50), nullable=False)
    phone = Column(String(10), nullable=False)
    email = Column(String(255), nullable=False)
    role = Column(Enum('manager', 'student', name="role_enum"), nullable=False)
    disabled = Column(Boolean, default=False)

    # Relationships
    student = relationship("Student", back_populates="account", uselist=False)

    active_session = relationship(
        "ActiveSession",
        backref="account",
        cascade="all, delete-orphan",
        uselist=False  
    )
