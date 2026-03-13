from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import select, update
from typing import List
import uuid
from datetime import datetime
from app.database import get_db
from app.schemas.order import OrderCreate, OrderResponse, RefundRequest
from app.models.order import Order, Ticket
from app.models.seat import SeatInventory, Seat
from app.models.schedule import Schedule, TrainStop
from app.models.passenger import Passenger
from app.models.station import Station
from app.core.dependencies import get_current_user
from app.models.user import User

router = APIRouter()


def generate_order_no() -> str:
    return f"OD{datetime.now().strftime('%Y%m%d%H%M%S')}{str(uuid.uuid4().int)[:6]}"


def generate_ticket_no() -> str:
    return f"TK{datetime.now().strftime('%Y%m%d')}{str(uuid.uuid4().int)[:8]}"


@router.post("/", status_code=201)
def create_order(
    data: OrderCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    schedule = db.query(Schedule).filter(Schedule.id == data.schedule_id).first()
    if not schedule or schedule.is_cancelled:
        raise HTTPException(status_code=404, detail="班次不存在或已取消")

    from_stop = db.query(TrainStop).filter(
        TrainStop.train_id == schedule.train_id,
        TrainStop.station_id == data.from_station_id,
    ).first()
    to_stop = db.query(TrainStop).filter(
        TrainStop.train_id == schedule.train_id,
        TrainStop.station_id == data.to_station_id,
    ).first()
    if not from_stop or not to_stop:
        raise HTTPException(status_code=400, detail="站点信息错误")

    total_amount = 0
    ticket_objects = []

    for item in data.tickets:
        passenger = db.query(Passenger).filter(
            Passenger.id == item.passenger_id,
            Passenger.user_id == current_user.id,
        ).first()
        if not passenger:
            raise HTTPException(status_code=404, detail=f"乘客 {item.passenger_id} 不存在")

        # 锁定库存（悲观锁）
        inventory = (
            db.query(SeatInventory)
            .filter(
                SeatInventory.schedule_id == data.schedule_id,
                SeatInventory.from_stop_order == from_stop.stop_order,
                SeatInventory.to_stop_order == to_stop.stop_order,
                SeatInventory.seat_type == item.seat_type,
                SeatInventory.available_seats > 0,
            )
            .with_for_update()
            .first()
        )
        if not inventory:
            raise HTTPException(status_code=400, detail=f"{item.seat_type} 余票不足")

        inventory.available_seats -= 1
        total_amount += float(inventory.price)

        # 处理选座：验证指定座位是否可用
        chosen_seat_id = None
        if item.seat_id:
            seat = db.query(Seat).filter(
                Seat.id == item.seat_id,
                Seat.train_id == schedule.train_id,
                Seat.seat_type == item.seat_type,
            ).first()
            if not seat:
                raise HTTPException(status_code=400, detail=f"座位不存在或类型不匹配")

            # 检查该座位在此区间是否已被占用
            conflict = (
                db.query(Ticket)
                .filter(
                    Ticket.schedule_id == data.schedule_id,
                    Ticket.seat_id == item.seat_id,
                    Ticket.status == "valid",
                )
                .first()
            )
            if conflict:
                # 需进一步判断区间重叠
                cf_from = db.query(TrainStop).filter(
                    TrainStop.train_id == schedule.train_id,
                    TrainStop.station_id == conflict.from_station_id,
                ).first()
                cf_to = db.query(TrainStop).filter(
                    TrainStop.train_id == schedule.train_id,
                    TrainStop.station_id == conflict.to_station_id,
                ).first()
                if cf_from and cf_to:
                    if not (cf_to.stop_order <= from_stop.stop_order or
                            cf_from.stop_order >= to_stop.stop_order):
                        raise HTTPException(status_code=400, detail="该座位已被他人选定，请重新选座")
            chosen_seat_id = item.seat_id

        ticket_objects.append(Ticket(
            schedule_id=data.schedule_id,
            passenger_id=item.passenger_id,
            from_station_id=data.from_station_id,
            to_station_id=data.to_station_id,
            seat_type=item.seat_type,
            seat_id=chosen_seat_id,
            price=inventory.price,
            ticket_no=generate_ticket_no(),
            status="valid",
        ))

    order = Order(
        order_no=generate_order_no(),
        user_id=current_user.id,
        total_amount=total_amount,
        status="paid",   # 简化：直接设为已支付
        paid_at=datetime.now(),
    )
    db.add(order)
    db.flush()

    for ticket in ticket_objects:
        ticket.order_id = order.id
        db.add(ticket)

    db.commit()
    db.refresh(order)
    return {"message": "购票成功", "order_no": order.order_no, "order_id": order.id}


@router.get("/", response_model=List[dict])
def get_my_orders(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    orders = (
        db.query(Order)
        .filter(Order.user_id == current_user.id)
        .order_by(Order.created_at.desc())
        .all()
    )
    result = []
    for order in orders:
        result.append({
            "id": order.id,
            "order_no": order.order_no,
            "total_amount": float(order.total_amount),
            "status": order.status,
            "created_at": order.created_at.isoformat(),
            "ticket_count": len(order.tickets),
        })
    return result


@router.get("/{order_id}")
def get_order_detail(
    order_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    order = db.query(Order).filter(
        Order.id == order_id,
        Order.user_id == current_user.id,
    ).first()
    if not order:
        raise HTTPException(status_code=404, detail="订单不存在")

    schedule = order.tickets[0].schedule if order.tickets else None
    from_station = db.query(Station).filter(Station.id == order.tickets[0].from_station_id).first() if order.tickets else None
    to_station = db.query(Station).filter(Station.id == order.tickets[0].to_station_id).first() if order.tickets else None

    return {
        "id": order.id,
        "order_no": order.order_no,
        "status": order.status,
        "total_amount": float(order.total_amount),
        "created_at": order.created_at.isoformat(),
        "train_number": schedule.train.train_number if schedule else "",
        "travel_date": schedule.run_date if schedule else "",
        "from_station": from_station.name if from_station else "",
        "to_station": to_station.name if to_station else "",
        "tickets": [
            {
                "id": t.id,
                "ticket_no": t.ticket_no,
                "passenger_name": t.passenger.real_name,
                "seat_type": t.seat_type,
                "seat_no": f"{t.seat.carriage_no}车{t.seat.seat_no}" if t.seat else "待分配",
                "price": float(t.price),
                "status": t.status,
            }
            for t in order.tickets
        ],
    }


@router.post("/{order_id}/refund")
def refund_tickets(
    order_id: int,
    data: RefundRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    order = db.query(Order).filter(
        Order.id == order_id,
        Order.user_id == current_user.id,
    ).first()
    if not order:
        raise HTTPException(status_code=404, detail="订单不存在")

    refunded = 0
    for ticket_id in data.ticket_ids:
        ticket = next((t for t in order.tickets if t.id == ticket_id), None)
        if ticket and ticket.status == "valid":
            ticket.status = "refunded"
            refunded += float(ticket.price)

            # 恢复库存
            from_stop = db.query(TrainStop).filter(
                TrainStop.train_id == ticket.schedule.train_id,
                TrainStop.station_id == ticket.from_station_id,
            ).first()
            to_stop = db.query(TrainStop).filter(
                TrainStop.train_id == ticket.schedule.train_id,
                TrainStop.station_id == ticket.to_station_id,
            ).first()
            if from_stop and to_stop:
                inv = db.query(SeatInventory).filter(
                    SeatInventory.schedule_id == ticket.schedule_id,
                    SeatInventory.from_stop_order == from_stop.stop_order,
                    SeatInventory.to_stop_order == to_stop.stop_order,
                    SeatInventory.seat_type == ticket.seat_type,
                ).first()
                if inv:
                    inv.available_seats += 1

    # 若所有票均已退，更新订单状态
    if all(t.status == "refunded" for t in order.tickets):
        order.status = "refunded"

    db.commit()
    return {"message": "退票成功", "refunded_amount": refunded}
