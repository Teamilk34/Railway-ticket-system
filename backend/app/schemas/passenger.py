from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime


class PassengerCreate(BaseModel):
    real_name: str = Field(..., min_length=2, max_length=50)
    id_card: str = Field(..., min_length=18, max_length=18)
    phone: Optional[str] = Field(None, pattern=r"^1[3-9]\d{9}$")
    passenger_type: str = "adult"
    is_default: bool = False


class PassengerResponse(BaseModel):
    id: int
    real_name: str
    id_card: str
    phone: Optional[str]
    passenger_type: str
    is_default: bool

    class Config:
        from_attributes = True
