from sqlalchemy import Column, Integer, String, Boolean, Enum
from sqlalchemy.orm import relationship
from app.database import Base
import enum


class TrainType(str, enum.Enum):
    G = "G"   # 高速动车
    D = "D"   # 动车
    C = "C"   # 城际
    Z = "Z"   # 直达
    T = "T"   # 特快


class Train(Base):
    __tablename__ = "Trains"

    id = Column(Integer, primary_key=True, index=True)
    train_number = Column(String(10), unique=True, nullable=False)  # 如 G1, D301
    train_type = Column(String(5), nullable=False)
    total_seats_business = Column(Integer, default=0)   # 商务座
    total_seats_first = Column(Integer, default=0)      # 一等座
    total_seats_second = Column(Integer, default=0)     # 二等座
    is_active = Column(Boolean, default=True)

    stops = relationship("TrainStop", back_populates="train", order_by="TrainStop.stop_order")
    schedules = relationship("Schedule", back_populates="train")
