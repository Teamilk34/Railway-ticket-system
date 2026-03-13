from pydantic import BaseModel
from typing import List, Optional
from decimal import Decimal
from datetime import datetime


class TicketItem(BaseModel):
    passenger_id: int
    seat_type: str      # business/first/second
    seat_id: Optional[int] = None   # 指定座位ID（选座购票时传入）


class OrderCreate(BaseModel):
    schedule_id: int
    from_station_id: int
    to_station_id: int
    tickets: List[TicketItem]


class TicketResponse(BaseModel):
    id: int
    ticket_no: Optional[str]
    passenger_name: str
    seat_type: str
    carriage_no: Optional[int]
    seat_no: Optional[str]
    price: Decimal
    status: str

    class Config:
        from_attributes = True


class OrderResponse(BaseModel):
    id: int
    order_no: str
    train_number: str
    travel_date: str
    from_station: str
    to_station: str
    depart_time: str
    arrive_time: str
    total_amount: Decimal
    status: str
    created_at: datetime
    tickets: List[TicketResponse]

    class Config:
        from_attributes = True


class RefundRequest(BaseModel):
    ticket_ids: List[int]
