from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from app.database import get_db
from app.schemas.passenger import PassengerCreate, PassengerResponse
from app.models.passenger import Passenger
from app.core.dependencies import get_current_user
from app.models.user import User

router = APIRouter()


@router.get("/", response_model=List[PassengerResponse])
def list_passengers(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return db.query(Passenger).filter(Passenger.user_id == current_user.id).all()


@router.post("/", response_model=PassengerResponse, status_code=201)
def create_passenger(
    data: PassengerCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    passenger = Passenger(user_id=current_user.id, **data.model_dump())
    db.add(passenger)
    db.commit()
    db.refresh(passenger)
    return passenger


@router.delete("/{passenger_id}", status_code=204)
def delete_passenger(
    passenger_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    passenger = db.query(Passenger).filter(
        Passenger.id == passenger_id,
        Passenger.user_id == current_user.id,
    ).first()
    if not passenger:
        raise HTTPException(status_code=404, detail="乘客不存在")
    db.delete(passenger)
    db.commit()
