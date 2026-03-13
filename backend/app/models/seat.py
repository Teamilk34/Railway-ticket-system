from sqlalchemy import Column, Integer, String, ForeignKey, Numeric
from sqlalchemy.orm import relationship
from app.database import Base


class SeatInventory(Base):
    """分段余票库存（出发站-到达站区间）"""
    __tablename__ = "SeatInventory"

    id = Column(Integer, primary_key=True, index=True)
    schedule_id = Column(Integer, ForeignKey("Schedules.id"), nullable=False)
    from_stop_order = Column(Integer, nullable=False)   # 出发站序
    to_stop_order = Column(Integer, nullable=False)     # 到达站序
    seat_type = Column(String(20), nullable=False)      # business/first/second
    total_seats = Column(Integer, nullable=False)
    available_seats = Column(Integer, nullable=False)
    price = Column(Numeric(10, 2), nullable=False)

    schedule = relationship("Schedule", back_populates="seat_inventory")


class Seat(Base):
    """座位信息"""
    __tablename__ = "Seats"

    id = Column(Integer, primary_key=True, index=True)
    train_id = Column(Integer, ForeignKey("Trains.id"), nullable=False)
    carriage_no = Column(Integer, nullable=False)       # 车厢号
    seat_no = Column(String(5), nullable=False)         # 座位号 如 01A
    seat_type = Column(String(20), nullable=False)      # business/first/second
    window_side = Column(String(5))                     # A/F靠窗, C/D靠走廊

    tickets = relationship("Ticket", back_populates="seat")
