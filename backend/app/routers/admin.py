from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import func
from typing import List, Optional
from pydantic import BaseModel
from datetime import date, timedelta
from app.database import get_db
from app.core.dependencies import get_current_admin
from app.models.user import User
from app.models.train import Train
from app.models.schedule import Schedule, TrainStop
from app.models.seat import SeatInventory, Seat
from app.models.order import Order
from app.models.station import Station

router = APIRouter()


# ─── 数据概览 ─────────────────────────────────────────────

@router.get("/stats")
def dashboard_stats(
    db: Session = Depends(get_db),
    _: User = Depends(get_current_admin),
):
    today = date.today().isoformat()
    return {
        "total_users": db.query(User).count(),
        "total_trains": db.query(Train).filter(Train.is_active == True).count(),
        "total_orders": db.query(Order).count(),
        "today_orders": db.query(Order).filter(
            func.cast(Order.created_at, "DATE") >= today
        ).count(),
    }


@router.get("/users")
def list_users(
    db: Session = Depends(get_db),
    _: User = Depends(get_current_admin),
):
    users = db.query(User).all()
    return [
        {
            "id": u.id,
            "username": u.username,
            "real_name": u.real_name,
            "phone": u.phone,
            "is_active": u.is_active,
            "is_admin": u.is_admin,
            "created_at": u.created_at.isoformat(),
        }
        for u in users
    ]


# ─── Schema ───────────────────────────────────────────────

class StopIn(BaseModel):
    station_id: int
    stop_order: int
    arrive_time: Optional[str] = None
    depart_time: Optional[str] = None
    arrive_day_offset: int = 0
    depart_day_offset: int = 0
    distance_km: int = 0


class TrainCreate(BaseModel):
    train_number: str
    train_type: str
    total_seats_business: int = 0
    total_seats_first: int = 0
    total_seats_second: int = 0
    stops: List[StopIn] = []


class TrainUpdate(BaseModel):
    train_type: Optional[str] = None
    total_seats_business: Optional[int] = None
    total_seats_first: Optional[int] = None
    total_seats_second: Optional[int] = None
    is_active: Optional[bool] = None


class ScheduleCreate(BaseModel):
    train_id: int
    run_date: str   # YYYY-MM-DD


class ScheduleBatchCreate(BaseModel):
    train_id: int
    start_date: str
    end_date: str


class InventoryIn(BaseModel):
    from_stop_order: int
    to_stop_order: int
    seat_type: str
    total_seats: int
    price: float


# ─── 车站管理 ──────────────────────────────────────────────

@router.get("/stations")
def list_stations(
    db: Session = Depends(get_db),
    _: User = Depends(get_current_admin),
):
    stations = db.query(Station).order_by(Station.id).all()
    return [
        {
            "id": s.id,
            "name": s.name,
            "city": s.city,
            "province": s.province,
            "station_code": s.station_code,
            "is_active": s.is_active,
        }
        for s in stations
    ]


# ─── 列车管理 ──────────────────────────────────────────────

@router.get("/trains")
def list_trains(
    db: Session = Depends(get_db),
    _: User = Depends(get_current_admin),
):
    trains = db.query(Train).order_by(Train.id).all()
    result = []
    for t in trains:
        stops = []
        for s in t.stops:
            stops.append({
                "id": s.id,
                "stop_order": s.stop_order,
                "station_id": s.station_id,
                "station_name": s.station.name if s.station else "",
                "arrive_time": s.arrive_time,
                "depart_time": s.depart_time,
                "arrive_day_offset": s.arrive_day_offset,
                "depart_day_offset": s.depart_day_offset,
                "distance_km": s.distance_km,
            })
        result.append({
            "id": t.id,
            "train_number": t.train_number,
            "train_type": t.train_type,
            "total_seats_business": t.total_seats_business,
            "total_seats_first": t.total_seats_first,
            "total_seats_second": t.total_seats_second,
            "is_active": t.is_active,
            "stops": stops,
        })
    return result


@router.post("/trains")
def create_train(
    body: TrainCreate,
    db: Session = Depends(get_db),
    _: User = Depends(get_current_admin),
):
    if db.query(Train).filter(Train.train_number == body.train_number).first():
        raise HTTPException(status_code=400, detail="车次号已存在")

    train = Train(
        train_number=body.train_number,
        train_type=body.train_type,
        total_seats_business=body.total_seats_business,
        total_seats_first=body.total_seats_first,
        total_seats_second=body.total_seats_second,
    )
    db.add(train)
    db.flush()

    for stop_data in body.stops:
        stop = TrainStop(
            train_id=train.id,
            station_id=stop_data.station_id,
            stop_order=stop_data.stop_order,
            arrive_time=stop_data.arrive_time,
            depart_time=stop_data.depart_time,
            arrive_day_offset=stop_data.arrive_day_offset,
            depart_day_offset=stop_data.depart_day_offset,
            distance_km=stop_data.distance_km,
        )
        db.add(stop)

    db.commit()
    db.refresh(train)
    return {"id": train.id, "train_number": train.train_number}


@router.put("/trains/{train_id}")
def update_train(
    train_id: int,
    body: TrainUpdate,
    db: Session = Depends(get_db),
    _: User = Depends(get_current_admin),
):
    train = db.query(Train).filter(Train.id == train_id).first()
    if not train:
        raise HTTPException(status_code=404, detail="列车不存在")

    for field, value in body.dict(exclude_none=True).items():
        setattr(train, field, value)

    db.commit()
    return {"ok": True}


@router.delete("/trains/{train_id}")
def delete_train(
    train_id: int,
    db: Session = Depends(get_db),
    _: User = Depends(get_current_admin),
):
    train = db.query(Train).filter(Train.id == train_id).first()
    if not train:
        raise HTTPException(status_code=404, detail="列车不存在")

    # 软删除
    train.is_active = False
    db.commit()
    return {"ok": True}


# ─── 经停站管理 ────────────────────────────────────────────

@router.get("/trains/{train_id}/stops")
def get_train_stops(
    train_id: int,
    db: Session = Depends(get_db),
    _: User = Depends(get_current_admin),
):
    train = db.query(Train).filter(Train.id == train_id).first()
    if not train:
        raise HTTPException(status_code=404, detail="列车不存在")
    return [
        {
            "id": s.id,
            "stop_order": s.stop_order,
            "station_id": s.station_id,
            "station_name": s.station.name if s.station else "",
            "arrive_time": s.arrive_time,
            "depart_time": s.depart_time,
            "arrive_day_offset": s.arrive_day_offset,
            "depart_day_offset": s.depart_day_offset,
            "distance_km": s.distance_km,
        }
        for s in train.stops
    ]


@router.put("/trains/{train_id}/stops")
def replace_train_stops(
    train_id: int,
    stops: List[StopIn],
    db: Session = Depends(get_db),
    _: User = Depends(get_current_admin),
):
    """整体替换经停站配置"""
    train = db.query(Train).filter(Train.id == train_id).first()
    if not train:
        raise HTTPException(status_code=404, detail="列车不存在")

    db.query(TrainStop).filter(TrainStop.train_id == train_id).delete()

    for stop_data in stops:
        stop = TrainStop(
            train_id=train_id,
            station_id=stop_data.station_id,
            stop_order=stop_data.stop_order,
            arrive_time=stop_data.arrive_time,
            depart_time=stop_data.depart_time,
            arrive_day_offset=stop_data.arrive_day_offset,
            depart_day_offset=stop_data.depart_day_offset,
            distance_km=stop_data.distance_km,
        )
        db.add(stop)

    db.commit()
    return {"ok": True}


# ─── 班次管理 ──────────────────────────────────────────────

@router.get("/schedules")
def list_schedules(
    train_id: Optional[int] = None,
    run_date: Optional[str] = None,
    db: Session = Depends(get_db),
    _: User = Depends(get_current_admin),
):
    q = db.query(Schedule)
    if train_id:
        q = q.filter(Schedule.train_id == train_id)
    if run_date:
        q = q.filter(Schedule.run_date == run_date)
    schedules = q.order_by(Schedule.run_date.desc(), Schedule.id.desc()).limit(200).all()
    return [
        {
            "id": s.id,
            "train_id": s.train_id,
            "train_number": s.train.train_number if s.train else "",
            "run_date": s.run_date,
            "is_cancelled": s.is_cancelled,
            "inventory_count": len(s.seat_inventory),
        }
        for s in schedules
    ]


@router.post("/schedules")
def create_schedule(
    body: ScheduleCreate,
    db: Session = Depends(get_db),
    _: User = Depends(get_current_admin),
):
    existing = db.query(Schedule).filter(
        Schedule.train_id == body.train_id,
        Schedule.run_date == body.run_date,
    ).first()
    if existing:
        raise HTTPException(status_code=400, detail="该车次当日班次已存在")

    schedule = Schedule(train_id=body.train_id, run_date=body.run_date)
    db.add(schedule)
    db.commit()
    db.refresh(schedule)
    return {"id": schedule.id, "run_date": schedule.run_date}


@router.post("/schedules/batch")
def create_schedules_batch(
    body: ScheduleBatchCreate,
    db: Session = Depends(get_db),
    _: User = Depends(get_current_admin),
):
    """批量创建日期范围内的班次"""
    start = date.fromisoformat(body.start_date)
    end = date.fromisoformat(body.end_date)
    if end < start:
        raise HTTPException(status_code=400, detail="结束日期不能早于开始日期")
    if (end - start).days > 90:
        raise HTTPException(status_code=400, detail="批量创建范围不能超过90天")

    created = 0
    skipped = 0
    d = start
    while d <= end:
        run_date = d.isoformat()
        existing = db.query(Schedule).filter(
            Schedule.train_id == body.train_id,
            Schedule.run_date == run_date,
        ).first()
        if not existing:
            db.add(Schedule(train_id=body.train_id, run_date=run_date))
            created += 1
        else:
            skipped += 1
        d += timedelta(days=1)

    db.commit()
    return {"created": created, "skipped": skipped}


@router.put("/schedules/{schedule_id}/cancel")
def cancel_schedule(
    schedule_id: int,
    db: Session = Depends(get_db),
    _: User = Depends(get_current_admin),
):
    schedule = db.query(Schedule).filter(Schedule.id == schedule_id).first()
    if not schedule:
        raise HTTPException(status_code=404, detail="班次不存在")
    schedule.is_cancelled = True
    db.commit()
    return {"ok": True}


@router.put("/schedules/{schedule_id}/restore")
def restore_schedule(
    schedule_id: int,
    db: Session = Depends(get_db),
    _: User = Depends(get_current_admin),
):
    schedule = db.query(Schedule).filter(Schedule.id == schedule_id).first()
    if not schedule:
        raise HTTPException(status_code=404, detail="班次不存在")
    schedule.is_cancelled = False
    db.commit()
    return {"ok": True}


@router.delete("/schedules/{schedule_id}")
def delete_schedule(
    schedule_id: int,
    db: Session = Depends(get_db),
    _: User = Depends(get_current_admin),
):
    schedule = db.query(Schedule).filter(Schedule.id == schedule_id).first()
    if not schedule:
        raise HTTPException(status_code=404, detail="班次不存在")
    db.delete(schedule)
    db.commit()
    return {"ok": True}


# ─── 库存管理 ──────────────────────────────────────────────

@router.get("/schedules/{schedule_id}/inventory")
def get_schedule_inventory(
    schedule_id: int,
    db: Session = Depends(get_db),
    _: User = Depends(get_current_admin),
):
    items = db.query(SeatInventory).filter(SeatInventory.schedule_id == schedule_id).all()
    return [
        {
            "id": i.id,
            "from_stop_order": i.from_stop_order,
            "to_stop_order": i.to_stop_order,
            "seat_type": i.seat_type,
            "total_seats": i.total_seats,
            "available_seats": i.available_seats,
            "price": float(i.price),
        }
        for i in items
    ]


@router.post("/schedules/{schedule_id}/inventory")
def add_inventory(
    schedule_id: int,
    body: InventoryIn,
    db: Session = Depends(get_db),
    _: User = Depends(get_current_admin),
):
    schedule = db.query(Schedule).filter(Schedule.id == schedule_id).first()
    if not schedule:
        raise HTTPException(status_code=404, detail="班次不存在")

    inv = SeatInventory(
        schedule_id=schedule_id,
        from_stop_order=body.from_stop_order,
        to_stop_order=body.to_stop_order,
        seat_type=body.seat_type,
        total_seats=body.total_seats,
        available_seats=body.total_seats,
        price=body.price,
    )
    db.add(inv)
    db.commit()
    db.refresh(inv)
    return {"id": inv.id}


@router.post("/schedules/{schedule_id}/inventory/auto")
def auto_init_inventory(
    schedule_id: int,
    db: Session = Depends(get_db),
    _: User = Depends(get_current_admin),
):
    """根据列车座位配置自动初始化所有区间库存"""
    schedule = db.query(Schedule).filter(Schedule.id == schedule_id).first()
    if not schedule:
        raise HTTPException(status_code=404, detail="班次不存在")

    train = schedule.train
    stops = sorted(train.stops, key=lambda s: s.stop_order)
    n = len(stops)
    if n < 2:
        raise HTTPException(status_code=400, detail="经停站不足，无法初始化库存")

    # 删除已有库存
    db.query(SeatInventory).filter(SeatInventory.schedule_id == schedule_id).delete()

    seat_configs = []
    if train.total_seats_business > 0:
        seat_configs.append(("business", train.total_seats_business))
    if train.total_seats_first > 0:
        seat_configs.append(("first", train.total_seats_first))
    if train.total_seats_second > 0:
        seat_configs.append(("second", train.total_seats_second))

    # 价格系数（每公里）
    price_per_km = {"business": 0.9, "first": 0.5, "second": 0.3}

    created = 0
    for i in range(n - 1):
        for j in range(i + 1, n):
            from_stop = stops[i]
            to_stop = stops[j]
            dist = to_stop.distance_km - from_stop.distance_km
            for seat_type, total in seat_configs:
                price = round(max(dist * price_per_km.get(seat_type, 0.3), 10), 1)
                db.add(SeatInventory(
                    schedule_id=schedule_id,
                    from_stop_order=from_stop.stop_order,
                    to_stop_order=to_stop.stop_order,
                    seat_type=seat_type,
                    total_seats=total,
                    available_seats=total,
                    price=price,
                ))
                created += 1

    db.commit()
    return {"created": created}


@router.delete("/schedules/{schedule_id}/inventory/{inv_id}")
def delete_inventory(
    schedule_id: int,
    inv_id: int,
    db: Session = Depends(get_db),
    _: User = Depends(get_current_admin),
):
    inv = db.query(SeatInventory).filter(
        SeatInventory.id == inv_id,
        SeatInventory.schedule_id == schedule_id,
    ).first()
    if not inv:
        raise HTTPException(status_code=404, detail="库存记录不存在")
    db.delete(inv)
    db.commit()
    return {"ok": True}


# ─── 座位数据生成 ──────────────────────────────────────────

# 高铁座位布局常量
_SEAT_COLS = {
    "business": [("A", "A"), ("C", "C"), ("F", "F")],           # 1+2，每排3座，每厢8排
    "first":    [("A", "A"), ("C", "C"), ("D", "D"), ("F", "F")],  # 2+2，每排4座，每厢13排
    "second":   [("A", "A"), ("B", "B"), ("C", "C"), ("D", "D"), ("F", "F")],  # 3+2，每排5座，每厢17排
}
_ROWS_PER_CARRIAGE = {"business": 8, "first": 13, "second": 17}


def _generate_seats_for_train(train: Train, db: Session) -> int:
    """为一辆列车生成实体座位记录，返回生成数量。调用前应已清除旧数据。"""
    carriage_no = 1
    total_created = 0
    configs = []
    if train.total_seats_business > 0:
        configs.append(("business", train.total_seats_business))
    if train.total_seats_first > 0:
        configs.append(("first", train.total_seats_first))
    if train.total_seats_second > 0:
        configs.append(("second", train.total_seats_second))

    for seat_type, total in configs:
        cols = _SEAT_COLS[seat_type]
        rows_per_carriage = _ROWS_PER_CARRIAGE[seat_type]
        remaining = total

        while remaining > 0:
            for row in range(1, rows_per_carriage + 1):
                for col, window_side in cols:
                    if remaining <= 0:
                        break
                    seat_no = str(row).zfill(2) + col
                    db.add(Seat(
                        train_id=train.id,
                        carriage_no=carriage_no,
                        seat_no=seat_no,
                        seat_type=seat_type,
                        window_side=window_side,
                    ))
                    remaining -= 1
                    total_created += 1
                if remaining <= 0:
                    break
            carriage_no += 1

    return total_created


@router.post("/trains/{train_id}/generate-seats")
def generate_seats_for_train(
    train_id: int,
    db: Session = Depends(get_db),
    _: User = Depends(get_current_admin),
):
    """为指定列车生成实体座位数据（会先清除该车已有座位）"""
    train = db.query(Train).filter(Train.id == train_id).first()
    if not train:
        raise HTTPException(status_code=404, detail="列车不存在")

    db.query(Seat).filter(Seat.train_id == train_id).delete()
    count = _generate_seats_for_train(train, db)
    db.commit()
    return {"created": count, "train_number": train.train_number}


@router.post("/trains/generate-seats/all")
def generate_seats_all_trains(
    db: Session = Depends(get_db),
    _: User = Depends(get_current_admin),
):
    """为所有启用的列车生成实体座位数据（全量重建）"""
    trains = db.query(Train).filter(Train.is_active == True).all()
    db.query(Seat).filter(Seat.train_id.in_([t.id for t in trains])).delete(synchronize_session=False)

    result = []
    for train in trains:
        count = _generate_seats_for_train(train, db)
        result.append({"train_number": train.train_number, "created": count})

    db.commit()
    return {"trains": result, "total": sum(r["created"] for r in result)}
