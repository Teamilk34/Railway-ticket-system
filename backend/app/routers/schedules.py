from fastapi import APIRouter, Depends, Query, HTTPException
from sqlalchemy.orm import Session
from typing import List
from datetime import date, datetime
from app.database import get_db
from app.schemas.train import TrainSearchRequest, TrainSearchResult, SeatAvailability
from app.models.train import Train
from app.models.schedule import Schedule, TrainStop
from app.models.seat import SeatInventory, Seat
from app.models.order import Ticket
from app.models.station import Station

router = APIRouter()

SEAT_TYPE_MAP = {
    "business": "商务座",
    "first": "一等座",
    "second": "二等座",
}


@router.get("/search", response_model=List[TrainSearchResult])
def search_trains(
    from_station_id: int = Query(...),
    to_station_id: int = Query(...),
    travel_date: str = Query(..., pattern=r"^\d{4}-\d{2}-\d{2}$"),
    db: Session = Depends(get_db),
):
    # 找到所有经过出发站和到达站的列车（出发站在前）
    from_stops = (
        db.query(TrainStop)
        .filter(TrainStop.station_id == from_station_id)
        .all()
    )
    from_train_ids = {s.train_id: s.stop_order for s in from_stops}

    to_stops = (
        db.query(TrainStop)
        .filter(
            TrainStop.station_id == to_station_id,
            TrainStop.train_id.in_(from_train_ids.keys()),
        )
        .all()
    )

    # 筛选：到达站序 > 出发站序
    valid_train_ids = [
        s.train_id for s in to_stops
        if s.stop_order > from_train_ids[s.train_id]
    ]

    # 查询当天班次
    schedules = (
        db.query(Schedule)
        .filter(
            Schedule.train_id.in_(valid_train_ids),
            Schedule.run_date == travel_date,
            Schedule.is_cancelled == False,
        )
        .all()
    )

    from_station = db.query(Station).filter(Station.id == from_station_id).first()
    to_station = db.query(Station).filter(Station.id == to_station_id).first()

    results = []
    for schedule in schedules:
        from_stop = next(s for s in schedule.train.stops if s.station_id == from_station_id)
        to_stop = next(s for s in schedule.train.stops if s.station_id == to_station_id)

        # 查余票
        inventories = (
            db.query(SeatInventory)
            .filter(
                SeatInventory.schedule_id == schedule.id,
                SeatInventory.from_stop_order == from_stop.stop_order,
                SeatInventory.to_stop_order == to_stop.stop_order,
            )
            .all()
        )

        seats = [
            SeatAvailability(
                seat_type=inv.seat_type,
                seat_type_name=SEAT_TYPE_MAP.get(inv.seat_type, inv.seat_type),
                available_seats=inv.available_seats,
                price=inv.price,
            )
            for inv in inventories
        ]

        # 计算耗时（分钟）
        def to_minutes(time_str, day_offset):
            h, m = map(int, time_str.split(":"))
            return day_offset * 1440 + h * 60 + m

        duration = to_minutes(to_stop.arrive_time, to_stop.arrive_day_offset) - \
                   to_minutes(from_stop.depart_time, from_stop.depart_day_offset)

        results.append(TrainSearchResult(
            schedule_id=schedule.id,
            train_id=schedule.train_id,
            train_number=schedule.train.train_number,
            train_type=schedule.train.train_type,
            travel_date=travel_date,
            from_station=from_station.name,
            to_station=to_station.name,
            depart_time=from_stop.depart_time,
            arrive_time=to_stop.arrive_time,
            duration_minutes=duration,
            seats=seats,
        ))

    return results


@router.get("/stations")
def get_stations(keyword: str = Query(""), db: Session = Depends(get_db)):
    query = db.query(Station).filter(Station.is_active == True)
    if keyword:
        query = query.filter(
            Station.name.contains(keyword) | Station.pinyin.contains(keyword)
        )
    return query.limit(20).all()


@router.get("/today")
def get_today_schedules(db: Session = Depends(get_db)):
    """
    返回今日所有未取消的班次，过滤掉已发车（发车时间 < 当前时间）的班次。
    包含始发站、终点站、发车时间、到达时间、列车类型。
    按发车时间升序排列。
    """
    today = date.today().isoformat()
    now_minutes = datetime.now().hour * 60 + datetime.now().minute

    schedules = (
        db.query(Schedule)
        .filter(Schedule.run_date == today, Schedule.is_cancelled == False)
        .all()
    )

    results = []
    for sch in schedules:
        train = sch.train
        if not train or not train.is_active:
            continue
        stops = sorted(train.stops, key=lambda s: s.stop_order)
        if len(stops) < 2:
            continue

        first_stop = stops[0]
        last_stop = stops[-1]

        # 始发站发车时间
        depart_time = first_stop.depart_time  # HH:MM
        if not depart_time:
            continue

        # 过滤已发车：解析发车时间，与当前时间比较
        try:
            h, m = map(int, depart_time.split(":"))
            depart_minutes = first_stop.depart_day_offset * 1440 + h * 60 + m
        except Exception:
            continue
        if depart_minutes < now_minutes:
            continue

        # 查始发/终点站名
        origin_station = db.query(Station).filter(Station.id == first_stop.station_id).first()
        dest_station = db.query(Station).filter(Station.id == last_stop.station_id).first()

        results.append({
            "schedule_id": sch.id,
            "train_number": train.train_number,
            "train_type": train.train_type,
            "origin": origin_station.name if origin_station else "",
            "destination": dest_station.name if dest_station else "",
            "depart_time": depart_time,
            "arrive_time": last_stop.arrive_time or "",
            "duration_minutes": (
                last_stop.arrive_day_offset * 1440
                + int(last_stop.arrive_time.split(":")[0]) * 60
                + int(last_stop.arrive_time.split(":")[1])
                - depart_minutes
            ) if last_stop.arrive_time else 0,
            "stop_count": len(stops),
        })

    # 按发车时间升序
    results.sort(key=lambda r: r["depart_time"])
    return results


@router.get("/{schedule_id}/seats")
def get_seat_map(
    schedule_id: int,
    seat_type: str = Query(...),
    from_station_id: int = Query(...),
    to_station_id: int = Query(...),
    db: Session = Depends(get_db),
):
    """
    返回指定班次、座位类型的座位图。
    每个座位标注是否被该区间的有效票占用。
    """
    schedule = db.query(Schedule).filter(Schedule.id == schedule_id).first()
    if not schedule:
        from fastapi import HTTPException
        raise HTTPException(status_code=404, detail="班次不存在")

    # 查询出发/到达站序
    from_stop = db.query(TrainStop).filter(
        TrainStop.train_id == schedule.train_id,
        TrainStop.station_id == from_station_id,
    ).first()
    to_stop = db.query(TrainStop).filter(
        TrainStop.train_id == schedule.train_id,
        TrainStop.station_id == to_station_id,
    ).first()
    if not from_stop or not to_stop:
        from fastapi import HTTPException
        raise HTTPException(status_code=400, detail="站点信息错误")

    from_order = from_stop.stop_order
    to_order = to_stop.stop_order

    # 所有该类型座位
    all_seats = (
        db.query(Seat)
        .filter(Seat.train_id == schedule.train_id, Seat.seat_type == seat_type)
        .order_by(Seat.carriage_no, Seat.seat_no)
        .all()
    )

    # 查该班次+该区间已被占用的座位id（只要区间有重叠且票状态valid就算占用）
    # 重叠条件：已售票的区间与请求区间有交叉 = not(已售to <= 请求from OR 已售from >= 请求to)
    occupied_tickets = (
        db.query(Ticket)
        .join(Ticket.schedule)
        .filter(
            Ticket.schedule_id == schedule_id,
            Ticket.seat_id.isnot(None),
            Ticket.status == "valid",
        )
        .all()
    )

    # 找出与当前区间冲突的已售座位
    occupied_seat_ids = set()
    for ticket in occupied_tickets:
        # 获取已售票的出发/到达站序
        t_from_stop = db.query(TrainStop).filter(
            TrainStop.train_id == schedule.train_id,
            TrainStop.station_id == ticket.from_station_id,
        ).first()
        t_to_stop = db.query(TrainStop).filter(
            TrainStop.train_id == schedule.train_id,
            TrainStop.station_id == ticket.to_station_id,
        ).first()
        if t_from_stop and t_to_stop:
            t_from = t_from_stop.stop_order
            t_to = t_to_stop.stop_order
            # 区间重叠：not (t_to <= from_order or t_from >= to_order)
            if not (t_to <= from_order or t_from >= to_order):
                occupied_seat_ids.add(ticket.seat_id)

    # 组装结果，按车厢分组
    carriages = {}
    for seat in all_seats:
        c = seat.carriage_no
        if c not in carriages:
            carriages[c] = []
        carriages[c].append({
            "id": seat.id,
            "seat_no": seat.seat_no,
            "seat_type": seat.seat_type,
            "window_side": seat.window_side,
            "occupied": seat.id in occupied_seat_ids,
        })

    return {
        "schedule_id": schedule_id,
        "train_id": schedule.train_id,
        "seat_type": seat_type,
        "carriages": [
            {"carriage_no": c, "seats": seats}
            for c, seats in sorted(carriages.items())
        ],
    }
