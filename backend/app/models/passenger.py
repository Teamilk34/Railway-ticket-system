from sqlalchemy import Column, Integer, String, ForeignKey, Boolean
from sqlalchemy.orm import relationship
from app.database import Base


class Passenger(Base):
    __tablename__ = "Passengers"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("Users.id"), nullable=False)
    real_name = Column(String(50), nullable=False)
    id_card = Column(String(18), nullable=False)
    phone = Column(String(20))
    passenger_type = Column(String(20), default="adult")  # adult/child/student/senior
    is_default = Column(Boolean, default=False)

    user = relationship("User", back_populates="passengers")
    tickets = relationship("Ticket", back_populates="passenger")
