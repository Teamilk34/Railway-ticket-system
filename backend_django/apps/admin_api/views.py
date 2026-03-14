"""admin_api app 视图：管理员专用接口（统计、用户、列车、班次、库存、座位生成）。"""
from __future__ import annotations

from datetime import date, timedelta, datetime

from django.db import transaction
from django.db.models import Count
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.core.utils import bad_request, not_found
from apps.trains.models import Station, Train, TrainStop, Seat
from apps.schedules.models import Schedule, SeatInventory
from apps.users.models import User
from apps.orders.models import Order, Ticket

from .permissions import IsAdminUser


# ─── 数据概览 ──────────────────────────────────────────────────────────

class StatsView(APIView):
    permission_classes = [IsAdminUser]

    def get(self, request):
        today = date.today().isoformat()
        return Response({
            "total_users":  User.objects.count(),
            "total_trains": Train.objects.filter(is_active=True).count(),
            "total_orders": Order.objects.count(),
            "today_orders": Order.objects.filter(created_at__date=date.today()).count(),
        })


# ─── 订单管理 ──────────────────────────────────────────────────────────

class AdminOrdersView(APIView):
    permission_classes = [IsAdminUser]

    def get(self, request):
        orders = Order.objects.select_related("user").prefetch_related(
            "tickets__passenger", "tickets__from_station", "tickets__to_station",
            "tickets__schedule__train"
        ).order_by("-created_at")

        date_filter = request.query_params.get("date")
        if date_filter:
            orders = orders.filter(created_at__date=date_filter)

        return Response([{
            "id": o.id,
            "order_no": o.order_no,
            "username": o.user.username,
            "total_amount": float(o.total_amount),
            "status": o.status,
            "created_at": o.created_at.isoformat() if o.created_at else None,
            "ticket_count": o.tickets.count(),
            "train_number": o.tickets.first().schedule.train.train_number if o.tickets.first() else "",
            "from_station": o.tickets.first().from_station.name if o.tickets.first() else "",
            "to_station": o.tickets.first().to_station.name if o.tickets.first() else "",
        } for o in orders])


# ─── 用户管理 ──────────────────────────────────────────────────────────

class UsersView(APIView):
    permission_classes = [IsAdminUser]

    def get(self, request):
        users = User.objects.all().order_by("id")
        return Response([
            {
                "id": u.id,
                "username": u.username,
                "real_name": u.real_name,
                "phone": u.phone,
                "email": u.email,
                "is_active": u.is_active,
                "is_admin": u.is_admin,
                "created_at": u.created_at.isoformat() if u.created_at else None,
            }
            for u in users
        ])


# ─── 车站管理 ──────────────────────────────────────────────────────────

class StationsView(APIView):
    permission_classes = [IsAdminUser]

    def get(self, request):
        stations = Station.objects.all().order_by("id")
        return Response([
            {
                "id": s.id,
                "name": s.name,
                "city": s.city,
                "province": s.province,
                "station_code": s.station_code,
                "is_active": s.is_active,
            }
            for s in stations
        ])


# ─── 列车管理 ──────────────────────────────────────────────────────────

class TrainsView(APIView):
    permission_classes = [IsAdminUser]

    def get(self, request):
        trains = Train.objects.all().order_by("id")
        result = []
        for t in trains:
            stops = list(
                TrainStop.objects.filter(train=t)
                .select_related("station")
                .order_by("stop_order")
            )
            result.append(_train_dict(t, stops))
        return Response(result)

    def post(self, request):
        d = request.data
        train_number = (d.get("train_number") or "").strip()
        train_type   = (d.get("train_type") or "").strip()
        if not train_number or not train_type:
            return bad_request("train_number 和 train_type 不能为空")
        if Train.objects.filter(train_number=train_number).exists():
            return bad_request("车次号已存在")

        with transaction.atomic():
            train = Train(
                train_number=train_number,
                train_type=train_type,
                total_seats_business=int(d.get("total_seats_business", 0)),
                total_seats_first=int(d.get("total_seats_first", 0)),
                total_seats_second=int(d.get("total_seats_second", 0)),
                is_active=True,
            )
            train.save(force_insert=True)

            for stop_data in (d.get("stops") or []):
                TrainStop(
                    train=train,
                    station_id=stop_data["station_id"],
                    stop_order=stop_data["stop_order"],
                    arrive_time=stop_data.get("arrive_time"),
                    depart_time=stop_data.get("depart_time"),
                    arrive_day_offset=int(stop_data.get("arrive_day_offset", 0)),
                    depart_day_offset=int(stop_data.get("depart_day_offset", 0)),
                    distance_km=int(stop_data.get("distance_km", 0)),
                ).save(force_insert=True)

        return Response({"id": train.id, "train_number": train.train_number}, status=201)


class TrainDetailView(APIView):
    permission_classes = [IsAdminUser]

    def put(self, request, pk):
        try:
            train = Train.objects.get(id=pk)
        except Train.DoesNotExist:
            return not_found("列车不存在")

        d = request.data
        if "train_type" in d:
            train.train_type = d["train_type"]
        if "total_seats_business" in d:
            train.total_seats_business = int(d["total_seats_business"])
        if "total_seats_first" in d:
            train.total_seats_first = int(d["total_seats_first"])
        if "total_seats_second" in d:
            train.total_seats_second = int(d["total_seats_second"])
        if "is_active" in d:
            train.is_active = bool(d["is_active"])
        train.save()
        return Response({"ok": True})

    def delete(self, request, pk):
        try:
            train = Train.objects.get(id=pk)
        except Train.DoesNotExist:
            return not_found("列车不存在")
        train.is_active = False
        train.save()
        return Response({"ok": True})


# ─── 经停站管理 ────────────────────────────────────────────────────────

class TrainStopsView(APIView):
    permission_classes = [IsAdminUser]

    def get(self, request, pk):
        try:
            train = Train.objects.get(id=pk)
        except Train.DoesNotExist:
            return not_found("列车不存在")
        stops = list(
            TrainStop.objects.filter(train=train)
            .select_related("station")
            .order_by("stop_order")
        )
        return Response([_stop_dict(s) for s in stops])

    def put(self, request, pk):
        """整体替换经停站配置"""
        try:
            train = Train.objects.get(id=pk)
        except Train.DoesNotExist:
            return not_found("列车不存在")

        stops_data = request.data
        if not isinstance(stops_data, list):
            return bad_request("请求体需为经停站列表")

        with transaction.atomic():
            TrainStop.objects.filter(train=train).delete()
            for stop_data in stops_data:
                TrainStop(
                    train=train,
                    station_id=stop_data["station_id"],
                    stop_order=stop_data["stop_order"],
                    arrive_time=stop_data.get("arrive_time"),
                    depart_time=stop_data.get("depart_time"),
                    arrive_day_offset=int(stop_data.get("arrive_day_offset", 0)),
                    depart_day_offset=int(stop_data.get("depart_day_offset", 0)),
                    distance_km=int(stop_data.get("distance_km", 0)),
                ).save(force_insert=True)

        return Response({"ok": True})


# ─── 班次管理 ──────────────────────────────────────────────────────────

class AdminSchedulesView(APIView):
    permission_classes = [IsAdminUser]

    def get(self, request):
        q = Schedule.objects.select_related("train").prefetch_related("inventories")
        train_id = request.query_params.get("train_id")
        run_date = request.query_params.get("run_date")
        if train_id:
            q = q.filter(train_id=int(train_id))
        if run_date:
            q = q.filter(run_date=run_date)
        schedules = q.order_by("-run_date", "-id")[:200]
        return Response([
            {
                "id": s.id,
                "train_id": s.train_id,
                "train_number": s.train.train_number if s.train else "",
                "run_date": s.run_date,
                "is_cancelled": s.is_cancelled,
                "inventory_count": s.inventories.count(),
            }
            for s in schedules
        ])

    def post(self, request):
        d = request.data
        train_id = d.get("train_id")
        run_date = d.get("run_date")
        if not train_id or not run_date:
            return bad_request("缺少 train_id 或 run_date")
        if Schedule.objects.filter(train_id=train_id, run_date=run_date).exists():
            return bad_request("该车次当日班次已存在")
        schedule = Schedule(train_id=train_id, run_date=run_date)
        schedule.save(force_insert=True)
        return Response({"id": schedule.id, "run_date": schedule.run_date}, status=201)


class AdminSchedulesBatchView(APIView):
    """POST /api/admin/schedules/batch — 批量创建日期范围班次"""
    permission_classes = [IsAdminUser]

    def post(self, request):
        d = request.data
        train_id   = d.get("train_id")
        start_date = d.get("start_date")
        end_date   = d.get("end_date")
        if not train_id or not start_date or not end_date:
            return bad_request("缺少 train_id、start_date 或 end_date")

        start = date.fromisoformat(start_date)
        end   = date.fromisoformat(end_date)
        if end < start:
            return bad_request("结束日期不能早于开始日期")
        if (end - start).days > 90:
            return bad_request("批量创建范围不能超过90天")

        created = skipped = 0
        d = start
        with transaction.atomic():
            while d <= end:
                run_date = d.isoformat()
                if not Schedule.objects.filter(train_id=train_id, run_date=run_date).exists():
                    Schedule(train_id=train_id, run_date=run_date).save(force_insert=True)
                    created += 1
                else:
                    skipped += 1
                d += timedelta(days=1)

        return Response({"created": created, "skipped": skipped})


class AdminScheduleCancelView(APIView):
    """PUT /api/admin/schedules/<pk>/cancel"""
    permission_classes = [IsAdminUser]

    def put(self, request, pk):
        try:
            schedule = Schedule.objects.get(id=pk)
        except Schedule.DoesNotExist:
            return not_found("班次不存在")
        schedule.is_cancelled = True
        schedule.save()
        return Response({"ok": True})


class AdminScheduleRestoreView(APIView):
    """PUT /api/admin/schedules/<pk>/restore"""
    permission_classes = [IsAdminUser]

    def put(self, request, pk):
        try:
            schedule = Schedule.objects.get(id=pk)
        except Schedule.DoesNotExist:
            return not_found("班次不存在")
        schedule.is_cancelled = False
        schedule.save()
        return Response({"ok": True})


class AdminScheduleDeleteView(APIView):
    """DELETE /api/admin/schedules/<pk>"""
    permission_classes = [IsAdminUser]

    def delete(self, request, pk):
        try:
            schedule = Schedule.objects.get(id=pk)
        except Schedule.DoesNotExist:
            return not_found("班次不存在")
        schedule.delete()
        return Response({"ok": True})


# ─── 库存管理 ──────────────────────────────────────────────────────────

class AdminInventoryView(APIView):
    """GET/POST /api/admin/schedules/<pk>/inventory"""
    permission_classes = [IsAdminUser]

    def get(self, request, pk):
        items = SeatInventory.objects.filter(schedule_id=pk)
        return Response([
            {
                "id": i.id,
                "from_stop_order": i.from_stop_order,
                "to_stop_order":   i.to_stop_order,
                "seat_type":       i.seat_type,
                "total_seats":     i.total_seats,
                "available_seats": i.available_seats,
                "price":           float(i.price),
            }
            for i in items
        ])

    def post(self, request, pk):
        try:
            schedule = Schedule.objects.get(id=pk)
        except Schedule.DoesNotExist:
            return not_found("班次不存在")
        d = request.data
        inv = SeatInventory(
            schedule=schedule,
            from_stop_order=int(d["from_stop_order"]),
            to_stop_order=int(d["to_stop_order"]),
            seat_type=d["seat_type"],
            total_seats=int(d["total_seats"]),
            available_seats=int(d["total_seats"]),
            price=float(d["price"]),
        )
        inv.save(force_insert=True)
        return Response({"id": inv.id}, status=201)


class AdminInventoryAutoView(APIView):
    """POST /api/admin/schedules/<pk>/inventory/auto — 自动初始化库存"""
    permission_classes = [IsAdminUser]

    def post(self, request, pk):
        try:
            schedule = Schedule.objects.select_related("train").get(id=pk)
        except Schedule.DoesNotExist:
            return not_found("班次不存在")

        train = schedule.train
        stops = list(TrainStop.objects.filter(train=train).order_by("stop_order"))
        n = len(stops)
        if n < 2:
            return bad_request("经停站不足，无法初始化库存")

        seat_configs = []
        if train.total_seats_business > 0:
            seat_configs.append(("business", train.total_seats_business))
        if train.total_seats_first > 0:
            seat_configs.append(("first", train.total_seats_first))
        if train.total_seats_second > 0:
            seat_configs.append(("second", train.total_seats_second))

        price_per_km = {"business": 0.9, "first": 0.5, "second": 0.3}

        with transaction.atomic():
            SeatInventory.objects.filter(schedule=schedule).delete()
            created = 0
            for i in range(n - 1):
                for j in range(i + 1, n):
                    from_stop = stops[i]
                    to_stop   = stops[j]
                    dist = to_stop.distance_km - from_stop.distance_km
                    for seat_type, total in seat_configs:
                        price = round(max(dist * price_per_km.get(seat_type, 0.3), 10), 1)
                        SeatInventory(
                            schedule=schedule,
                            from_stop_order=from_stop.stop_order,
                            to_stop_order=to_stop.stop_order,
                            seat_type=seat_type,
                            total_seats=total,
                            available_seats=total,
                            price=price,
                        ).save(force_insert=True)
                        created += 1

        return Response({"created": created})


class AdminInventoryDeleteView(APIView):
    """DELETE /api/admin/schedules/<pk>/inventory/<inv_id>"""
    permission_classes = [IsAdminUser]

    def delete(self, request, pk, inv_id):
        try:
            inv = SeatInventory.objects.get(id=inv_id, schedule_id=pk)
        except SeatInventory.DoesNotExist:
            return not_found("库存记录不存在")
        inv.delete()
        return Response({"ok": True})


# ─── 座位数据生成 ──────────────────────────────────────────────────────

_SEAT_COLS = {
    "business": [("A", "A"), ("C", "C"), ("F", "F")],
    "first":    [("A", "A"), ("C", "C"), ("D", "D"), ("F", "F")],
    "second":   [("A", "A"), ("B", "B"), ("C", "C"), ("D", "D"), ("F", "F")],
}
_ROWS_PER_CARRIAGE = {"business": 8, "first": 13, "second": 17}


def _generate_seats_for_train(train: Train) -> int:
    """为一辆列车生成实体座位记录，返回生成数量。调用前应已清除旧数据。"""
    # 检查是否已有座位，如果有则跳过
    if Seat.objects.filter(train=train).exists():
        return 0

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
                    Seat(
                        train=train,
                        carriage_no=carriage_no,
                        seat_no=str(row).zfill(2) + col,
                        seat_type=seat_type,
                        window_side=window_side,
                    ).save(force_insert=True)
                    remaining -= 1
                    total_created += 1
                if remaining <= 0:
                    break
            carriage_no += 1

    return total_created


class GenerateSeatsView(APIView):
    """POST /api/admin/trains/<pk>/generate-seats"""
    permission_classes = [IsAdminUser]

    def post(self, request, pk):
        try:
            train = Train.objects.get(id=pk)
        except Train.DoesNotExist:
            return not_found("列车不存在")

        with transaction.atomic():
            Seat.objects.filter(train=train).delete()
            count = _generate_seats_for_train(train)

        return Response({"created": count, "train_number": train.train_number})


class GenerateSeatsAllView(APIView):
    """POST /api/admin/trains/generate-seats/all"""
    permission_classes = [IsAdminUser]

    def post(self, request):
        from apps.orders.models import Ticket
        trains = list(Train.objects.filter(is_active=True))

        with transaction.atomic():
            # 只删除未被使用的座位
            used_seat_ids = Ticket.objects.filter(seat__isnull=False).values_list('seat_id', flat=True)
            Seat.objects.filter(train__in=trains).exclude(id__in=used_seat_ids).delete()

            result = []
            for train in trains:
                count = _generate_seats_for_train(train)
                result.append({"train_number": train.train_number, "created": count})

        return Response({
            "trains": result,
            "total": sum(r["created"] for r in result),
        })


# ─── 辅助 ────────────────────────────────────────────────────────────

def _train_dict(t: Train, stops: list) -> dict:
    return {
        "id": t.id,
        "train_number": t.train_number,
        "train_type": t.train_type,
        "total_seats_business": t.total_seats_business,
        "total_seats_first": t.total_seats_first,
        "total_seats_second": t.total_seats_second,
        "is_active": t.is_active,
        "stops": [_stop_dict(s) for s in stops],
    }


def _stop_dict(s: TrainStop) -> dict:
    return {
        "id": s.id,
        "stop_order": s.stop_order,
        "station_id": s.station_id,
        "station_name": s.station.name if s.station_id else "",
        "arrive_time": s.arrive_time,
        "depart_time": s.depart_time,
        "arrive_day_offset": s.arrive_day_offset,
        "depart_day_offset": s.depart_day_offset,
        "distance_km": s.distance_km,
    }
