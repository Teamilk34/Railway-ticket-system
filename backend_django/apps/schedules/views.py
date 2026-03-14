"""schedules app 视图：车次搜索、今日车次、班次详情、座位图。"""
from __future__ import annotations

from datetime import date, datetime

from django.db.models import Prefetch, Q
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.core.utils import bad_request, not_found
from apps.trains.models import TrainStop, Seat

from .models import Schedule, SeatInventory


class ScheduleSearchView(APIView):
    """GET /api/schedules/search?from=北京&to=上海&date=2025-01-01"""
    authentication_classes = []
    permission_classes = []

    def get(self, request):
        from_station_id = request.query_params.get("from_station_id", "").strip()
        to_station_id = request.query_params.get("to_station_id", "").strip()
        run_date = request.query_params.get("travel_date", "").strip()

        if not from_station_id or not to_station_id or not run_date:
            return bad_request("缺少参数：from_station_id、to_station_id、travel_date")

        # 找出包含出发站和终到站的列车
        from_stops = TrainStop.objects.filter(
            station_id=from_station_id
        ).values("train_id", "stop_order", "station__name", "depart_time", "depart_day_offset")

        to_stops = TrainStop.objects.filter(
            station_id=to_station_id
        ).values("train_id", "stop_order", "station__name", "arrive_time", "arrive_day_offset")

        from_map = {r["train_id"]: r for r in from_stops}
        to_map   = {r["train_id"]: r for r in to_stops}

        valid_train_ids = [
            tid for tid in from_map
            if tid in to_map and from_map[tid]["stop_order"] < to_map[tid]["stop_order"]
        ]

        schedules = (
            Schedule.objects
            .filter(train_id__in=valid_train_ids, run_date=run_date, is_cancelled=False)
            .select_related("train")
            .prefetch_related("inventories")
        )

        result = []
        from datetime import datetime, date
        now = datetime.now()
        today = date.today()

        for sch in schedules:
            f = from_map[sch.train_id]
            t = to_map[sch.train_id]

            # 过滤已发车的车次
            if sch.run_date == today and f["depart_time"]:
                depart_datetime = datetime.strptime(f["depart_time"], "%H:%M").replace(
                    year=now.year, month=now.month, day=now.day
                )
                if depart_datetime < now:
                    continue

            inv = {
                inv.seat_type: inv
                for inv in sch.inventories.all()
                if inv.from_stop_order == f["stop_order"] and inv.to_stop_order == t["stop_order"]
            }
            result.append(_schedule_dict(sch, f, t, inv))

        result.sort(key=lambda x: x["depart_time"] or "")
        return Response(result)


class TodayScheduleView(APIView):
    """GET /api/schedules/today — 今日所有未取消班次，过滤已发车"""
    authentication_classes = []
    permission_classes = []

    def get(self, request):
        today = date.today().isoformat()
        now = datetime.now()
        now_minutes = now.hour * 60 + now.minute

        schedules = (
            Schedule.objects
            .filter(run_date=today, is_cancelled=False)
            .select_related("train")
            .prefetch_related(
                Prefetch(
                    "train__stops",
                    queryset=TrainStop.objects.select_related("station").order_by("stop_order"),
                )
            )
        )

        result = []
        for s in schedules:
            stops = list(s.train.stops.all())
            if not stops:
                continue
            first_stop = stops[0]
            depart_time = first_stop.depart_time or ""
            if depart_time:
                try:
                    h, m = map(int, depart_time.split(":"))
                    if h * 60 + m < now_minutes:
                        continue  # 已发车，过滤掉
                except Exception:
                    pass
            result.append(_today_dict(s, stops))

        result.sort(key=lambda x: x["depart_time"] or "")
        return Response(result)


class ScheduleDetailView(APIView):
    """GET /api/schedules/<id>"""
    authentication_classes = []
    permission_classes = []

    def get(self, request, pk):
        try:
            sch = Schedule.objects.select_related("train").get(id=pk)
        except Schedule.DoesNotExist:
            return not_found("班次不存在")
        stops = TrainStop.objects.filter(train=sch.train).select_related("station").order_by("stop_order")
        inventories = SeatInventory.objects.filter(schedule=sch)
        return Response(_detail_dict(sch, list(stops), list(inventories)))


class ScheduleSeatMapView(APIView):
    """GET /api/schedules/<id>/seats?from_stop=1&to_stop=3&seat_type=second"""
    authentication_classes = []
    permission_classes = []

    def get(self, request, pk):
        try:
            sch = Schedule.objects.get(id=pk)
        except Schedule.DoesNotExist:
            return not_found("班次不存在")

        from_station_id = request.query_params.get("from_station_id")
        to_station_id = request.query_params.get("to_station_id")
        seat_type = request.query_params.get("seat_type", "second")

        if not from_station_id or not to_station_id:
            return bad_request("缺少 from_station_id 或 to_station_id 参数")

        # 查找经停站顺序
        try:
            from_stop = TrainStop.objects.get(train=sch.train, station_id=from_station_id)
            to_stop = TrainStop.objects.get(train=sch.train, station_id=to_station_id)
            from_order = from_stop.stop_order
            to_order = to_stop.stop_order
        except TrainStop.DoesNotExist:
            return bad_request("车站不在该列车的经停站中")

        # 已被占用的座位 id（在该区间内有有效票的）
        # 区间重叠条件：NOT (ticket_to <= from_order OR ticket_from >= to_order)
        from apps.orders.models import Ticket

        valid_tickets = Ticket.objects.filter(
            schedule=sch,
            status="valid",
            seat__isnull=False,
        ).select_related("from_station", "to_station")

        occupied_seat_ids: set[int] = set()
        for ticket in valid_tickets:
            try:
                t_from = TrainStop.objects.get(train=sch.train, station=ticket.from_station).stop_order
                t_to   = TrainStop.objects.get(train=sch.train, station=ticket.to_station).stop_order
                # 区间重叠
                if not (t_to <= from_order or t_from >= to_order):
                    occupied_seat_ids.add(ticket.seat_id)
            except TrainStop.DoesNotExist:
                pass

        seats = Seat.objects.filter(
            train=sch.train,
            seat_type=seat_type,
        ).order_by("carriage_no", "seat_no")

        carriages: dict[int, list] = {}
        for s in seats:
            carriages.setdefault(s.carriage_no, []).append({
                "id": s.id,
                "seat_no": s.seat_no,
                "seat_type": s.seat_type,
                "window_side": s.window_side,
                "is_occupied": s.id in occupied_seat_ids,
            })

        return Response({
            "schedule_id": pk,
            "seat_type": seat_type,
            "carriages": [
                {"carriage_no": k, "seats": v}
                for k, v in sorted(carriages.items())
            ],
        })


# ─── 辅助 ────────────────────────────────────────────────────────────

def _schedule_dict(sch, from_stop, to_stop, inv: dict) -> dict:
    def inv_info(seat_type):
        i = inv.get(seat_type)
        return {
            "available": i.available_seats if i else 0,
            "price": float(i.price) if i else None,
        }

    # 计算运行时间
    from datetime import datetime
    duration = None
    if from_stop["depart_time"] and to_stop["arrive_time"]:
        fmt = "%H:%M"
        t1 = datetime.strptime(from_stop["depart_time"], fmt)
        t2 = datetime.strptime(to_stop["arrive_time"], fmt)
        duration = int((t2 - t1).total_seconds() / 60)

    # 座位类型映射
    seat_type_names = {
        "business": "商务座",
        "first": "一等座",
        "second": "二等座"
    }

    seats = []
    for seat_type in ["business", "first", "second"]:
        info = inv_info(seat_type)
        if info["price"] is not None:
            seats.append({
                "seat_type": seat_type,
                "seat_type_name": seat_type_names[seat_type],
                "available_seats": info["available"],
                "price": info["price"]
            })

    return {
        "schedule_id": sch.id,
        "train_id": sch.train_id,
        "train_number": sch.train.train_number,
        "train_type": sch.train.train_type,
        "run_date": sch.run_date,
        "from_station": from_stop["station__name"],
        "to_station": to_stop["station__name"],
        "from_stop_order": from_stop["stop_order"],
        "to_stop_order": to_stop["stop_order"],
        "depart_time": from_stop["depart_time"],
        "arrive_time": to_stop["arrive_time"],
        "duration_minutes": duration,
        "seats": seats,
    }


def _today_dict(sch: Schedule, stops: list) -> dict:
    first_stop = stops[0] if stops else None
    last_stop  = stops[-1] if stops else None
    duration = None
    if first_stop and last_stop and first_stop.depart_time and last_stop.arrive_time:
        from datetime import datetime
        fmt = "%H:%M"
        t1 = datetime.strptime(first_stop.depart_time, fmt)
        t2 = datetime.strptime(last_stop.arrive_time, fmt)
        duration = int((t2 - t1).total_seconds() / 60)
    return {
        "schedule_id": sch.id,
        "train_number": sch.train.train_number,
        "train_type": sch.train.train_type,
        "run_date": sch.run_date,
        "origin": first_stop.station.name if first_stop else "",
        "destination": last_stop.station.name if last_stop else "",
        "depart_time": first_stop.depart_time if first_stop else "",
        "arrive_time": last_stop.arrive_time if last_stop else "",
        "duration_minutes": duration,
        "stop_count": len(stops),
        "is_cancelled": sch.is_cancelled,
    }


def _detail_dict(sch: Schedule, stops, inventories) -> dict:
    return {
        "id": sch.id,
        "train_id": sch.train_id,
        "train_number": sch.train.train_number,
        "run_date": sch.run_date,
        "is_cancelled": sch.is_cancelled,
        "stops": [
            {
                "station_id": s.station_id,
                "station_name": s.station.name,
                "stop_order": s.stop_order,
                "arrive_time": s.arrive_time,
                "depart_time": s.depart_time,
                "arrive_day_offset": s.arrive_day_offset,
                "depart_day_offset": s.depart_day_offset,
            }
            for s in stops
        ],
        "inventories": [
            {
                "from_stop_order": i.from_stop_order,
                "to_stop_order":   i.to_stop_order,
                "seat_type":       i.seat_type,
                "total_seats":     i.total_seats,
                "available_seats": i.available_seats,
                "price":           float(i.price),
            }
            for i in inventories
        ],
    }
