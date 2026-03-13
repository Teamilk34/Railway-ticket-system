from sqlalchemy import Column, Integer, String, Time, ForeignKey, Boolean
from sqlalchemy.orm import relationship
from app.database import Base


class TrainStop(Base):
    """列车经停站"""
    __tablename__ = "TrainStops"

    id = Column(Integer, primary_key=True, index=True)
    train_id = Column(Integer, ForeignKey("Trains.id"), nullable=False)
    station_id = Column(Integer, ForeignKey("Stations.id"), nullable=False)
    stop_order = Column(Integer, nullable=False)       # 站序（0起始）
    arrive_time = Column(String(5))                    # 到达时间 HH:MM，始发站为null
    depart_time = Column(String(5))                    # 出发时间 HH:MM，终点站为null
    arrive_day_offset = Column(Integer, default=0)     # 跨天偏移
    depart_day_offset = Column(Integer, default=0)
    distance_km = Column(Integer, default=0)           # 距始发站里程

    train = relationship("Train", back_populates="stops")
    station = relationship("Station", foreign_keys=[station_id], back_populates="departures")


class Schedule(Base):
    """运营日期班次"""
    __tablename__ = "Schedules"

    id = Column(Integer, primary_key=True, index=True)
    train_id = Column(Integer, ForeignKey("Trains.id"), nullable=False)
    run_date = Column(String(10), nullable=False)      # 运行日期 YYYY-MM-DD
    is_cancelled = Column(Boolean, default=False)

    train = relationship("Train", back_populates="schedules")
    seat_inventory = relationship("SeatInventory", back_populates="schedule", cascade="all, delete-orphan")
    tickets = relationship("Ticket", back_populates="schedule")
