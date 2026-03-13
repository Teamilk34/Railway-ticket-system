from sqlalchemy import Column, Integer, String, Boolean
from sqlalchemy.orm import relationship
from app.database import Base


class Station(Base):
    __tablename__ = "Stations"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(50), unique=True, nullable=False)
    pinyin = Column(String(100))          # 拼音，用于搜索
    city = Column(String(50), nullable=False)
    province = Column(String(50))
    station_code = Column(String(10), unique=True)  # 车站电报码
    is_active = Column(Boolean, default=True)

    departures = relationship("TrainStop", foreign_keys="TrainStop.station_id", back_populates="station")
