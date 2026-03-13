from pydantic import BaseModel, Field
from typing import Optional, List
from decimal import Decimal


class TrainStopInfo(BaseModel):
    stop_order: int
    station_id: int
    station_name: str
    arrive_time: Optional[str]
    depart_time: Optional[str]
    arrive_day_offset: int
    depart_day_offset: int
    distance_km: int

    class Config:
        from_attributes = True


class TrainSearchRequest(BaseModel):
    from_station_id: int
    to_station_id: int
    travel_date: str = Field(..., pattern=r"^\d{4}-\d{2}-\d{2}$")


class SeatAvailability(BaseModel):
    seat_type: str
    seat_type_name: str
    available_seats: int
    price: Decimal


class TrainSearchResult(BaseModel):
    schedule_id: int
    train_id: int
    train_number: str
    train_type: str
    travel_date: str
    from_station: str
    to_station: str
    depart_time: str
    arrive_time: str
    duration_minutes: int
    seats: List[SeatAvailability]
