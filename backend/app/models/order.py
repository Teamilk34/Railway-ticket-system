from sqlalchemy import Column, Integer, String, ForeignKey, DateTime, Numeric, Text
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.database import Base


class Order(Base):
    __tablename__ = "Orders"

    id = Column(Integer, primary_key=True, index=True)
    order_no = Column(String(30), unique=True, nullable=False)   # 订单号
    user_id = Column(Integer, ForeignKey("Users.id"), nullable=False)
    total_amount = Column(Numeric(10, 2), nullable=False)
    status = Column(String(20), default="pending")  # pending/paid/cancelled/refunded
    pay_method = Column(String(20))
    paid_at = Column(DateTime)
    created_at = Column(DateTime, server_default=func.now())
    remark = Column(Text)

    user = relationship("User", back_populates="orders")
    tickets = relationship("Ticket", back_populates="order", cascade="all, delete-orphan")


class Ticket(Base):
    __tablename__ = "Tickets"

    id = Column(Integer, primary_key=True, index=True)
    order_id = Column(Integer, ForeignKey("Orders.id"), nullable=False)
    schedule_id = Column(Integer, ForeignKey("Schedules.id"), nullable=False)
    passenger_id = Column(Integer, ForeignKey("Passengers.id"), nullable=False)
    seat_id = Column(Integer, ForeignKey("Seats.id"))
    from_station_id = Column(Integer, ForeignKey("Stations.id"), nullable=False)
    to_station_id = Column(Integer, ForeignKey("Stations.id"), nullable=False)
    seat_type = Column(String(20), nullable=False)
    price = Column(Numeric(10, 2), nullable=False)
    ticket_no = Column(String(30), unique=True)   # 票号
    status = Column(String(20), default="valid")  # valid/used/refunded

    order = relationship("Order", back_populates="tickets")
    schedule = relationship("Schedule", back_populates="tickets")
    passenger = relationship("Passenger", back_populates="tickets")
    seat = relationship("Seat", back_populates="tickets")
    from_station = relationship("Station", foreign_keys=[from_station_id])
    to_station = relationship("Station", foreign_keys=[to_station_id])
