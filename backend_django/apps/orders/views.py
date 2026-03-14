"""orders app 视图：下单、订单列表、订单详情、退票。"""
from __future__ import annotations

import uuid
from datetime import datetime

from django.db import transaction
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.core.utils import bad_request, not_found
from apps.schedules.models import Schedule, SeatInventory
from apps.trains.models import Station, Seat, TrainStop
from apps.users.models import Passenger

from .models import Order, Ticket


def _gen_order_no() -> str:
    return "ORD" + datetime.now().strftime("%Y%m%d%H%M%S") + uuid.uuid4().hex[:6].upper()


def _gen_ticket_no() -> str:
    return "TK" + uuid.uuid4().hex[:12].upper()


class OrderListView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        orders = (
            Order.objects
            .filter(user=request.user)
            .prefetch_related("tickets__passenger", "tickets__from_station",
                              "tickets__to_station", "tickets__schedule__train",
                              "tickets__seat")
            .order_by("-created_at")
        )
        return Response([_order_dict(o) for o in orders])

    def post(self, request):
        """
        body: {
            schedule_id, from_station_id, to_station_id,
            seat_type,
            passengers: [{passenger_id, seat_id?}]
        }
        """
        d = request.data
        required = ["schedule_id", "from_station_id", "to_station_id", "seat_type", "passengers"]
        for f in required:
            if not d.get(f):
                return bad_request(f"缺少字段：{f}")

        try:
            schedule     = Schedule.objects.select_related("train").get(id=d["schedule_id"])
            from_station = Station.objects.get(id=d["from_station_id"])
            to_station   = Station.objects.get(id=d["to_station_id"])
        except (Schedule.DoesNotExist, Station.DoesNotExist):
            return not_found("班次或车站不存在")

        if schedule.is_cancelled:
            return bad_request("该班次已取消")

        seat_type = d["seat_type"]
        passengers_data = d["passengers"]
        if not isinstance(passengers_data, list) or len(passengers_data) == 0:
            return bad_request("passengers 不能为空")

        # 获取经停站信息
        try:
            from_ts = TrainStop.objects.get(train=schedule.train, station=from_station)
            to_ts   = TrainStop.objects.get(train=schedule.train, station=to_station)
        except TrainStop.DoesNotExist:
            return bad_request("车站不在该列车经停站中")

        if from_ts.stop_order >= to_ts.stop_order:
            return bad_request("出发站必须在终到站之前")

        # 获取库存
        try:
            inv = SeatInventory.objects.get(
                schedule=schedule,
                from_stop_order=from_ts.stop_order,
                to_stop_order=to_ts.stop_order,
                seat_type=seat_type,
            )
        except SeatInventory.DoesNotExist:
            return bad_request("该区间无此座位类型")

        if inv.available_seats < len(passengers_data):
            return bad_request("余票不足")

        # 校验乘客归属
        passenger_ids = [p["passenger_id"] for p in passengers_data]
        passengers    = list(Passenger.objects.filter(id__in=passenger_ids, user=request.user))
        if len(passengers) != len(passenger_ids):
            return bad_request("乘客不存在或不属于当前用户")
        passenger_map = {p.id: p for p in passengers}

        # 创建订单
        with transaction.atomic():
            order = Order(
                order_no=_gen_order_no(),
                user=request.user,
                total_amount=inv.price * len(passengers_data),
                status="paid",   # 直接设为已支付
                pay_method="online",
                paid_at=datetime.now(),
            )
            order.save(force_insert=True)

            for pdata in passengers_data:
                seat = None
                if pdata.get("seat_id"):
                    try:
                        seat = Seat.objects.get(id=pdata["seat_id"], train=schedule.train,
                                                seat_type=seat_type)
                    except Seat.DoesNotExist:
                        pass

                ticket = Ticket(
                    order=order,
                    schedule=schedule,
                    passenger=passenger_map[pdata["passenger_id"]],
                    seat=seat,
                    from_station=from_station,
                    to_station=to_station,
                    seat_type=seat_type,
                    price=inv.price,
                    ticket_no=_gen_ticket_no(),
                    status="valid",
                )
                ticket.save(force_insert=True)

            # 扣减库存
            SeatInventory.objects.filter(id=inv.id).update(
                available_seats=inv.available_seats - len(passengers_data)
            )

        # 重新查询带关联数据的 order
        order = Order.objects.prefetch_related(
            "tickets__passenger", "tickets__from_station",
            "tickets__to_station", "tickets__schedule__train", "tickets__seat"
        ).get(id=order.id)
        return Response(_order_dict(order), status=201)


class OrderDetailView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request, pk):
        try:
            order = Order.objects.prefetch_related(
                "tickets__passenger", "tickets__from_station",
                "tickets__to_station", "tickets__schedule__train", "tickets__seat"
            ).get(id=pk, user=request.user)
        except Order.DoesNotExist:
            return not_found("订单不存在")
        return Response(_order_dict(order))


class OrderRefundView(APIView):
    """POST /api/orders/<id>/refund"""
    permission_classes = [IsAuthenticated]

    def post(self, request, pk):
        try:
            order = Order.objects.prefetch_related("tickets").get(id=pk, user=request.user)
        except Order.DoesNotExist:
            return not_found("订单不存在")

        if order.status not in ("paid",):
            return bad_request(f"当前状态 {order.status} 不可退款")

        with transaction.atomic():
            order.status = "refunded"
            order.save()
            for ticket in order.tickets.all():
                if ticket.status == "valid":
                    # 还原库存
                    try:
                        from_ts = TrainStop.objects.get(
                            train=ticket.schedule.train, station=ticket.from_station)
                        to_ts   = TrainStop.objects.get(
                            train=ticket.schedule.train, station=ticket.to_station)
                        SeatInventory.objects.filter(
                            schedule=ticket.schedule,
                            from_stop_order=from_ts.stop_order,
                            to_stop_order=to_ts.stop_order,
                            seat_type=ticket.seat_type,
                        ).update(available_seats=models_F("available_seats") + 1)
                    except Exception:
                        pass
                    ticket.status = "refunded"
                    ticket.save()

        return Response({"detail": "退款成功", "order_no": order.order_no})


# ─── 辅助 ────────────────────────────────────────────────────────────

def _ticket_dict(t: Ticket) -> dict:
    return {
        "id": t.id,
        "ticket_no": t.ticket_no,
        "passenger_name": t.passenger.real_name,
        "seat_type": t.seat_type,
        "price": float(t.price),
        "seat_no": f"{t.seat.carriage_no}车{t.seat.seat_no}号" if t.seat_id else "待分配",
        "status": t.status,
    }


def _order_dict(o: Order) -> dict:
    from apps.trains.models import TrainStop
    first_ticket = o.tickets.first()
    depart_time = ""
    arrive_time = ""
    if first_ticket:
        try:
            from_stop = TrainStop.objects.get(train=first_ticket.schedule.train, station=first_ticket.from_station)
            to_stop = TrainStop.objects.get(train=first_ticket.schedule.train, station=first_ticket.to_station)
            depart_time = from_stop.depart_time
            arrive_time = to_stop.arrive_time
        except TrainStop.DoesNotExist:
            pass

    return {
        "id": o.id,
        "order_no": o.order_no,
        "total_amount": float(o.total_amount),
        "status": o.status,
        "created_at": o.created_at.isoformat() if o.created_at else None,
        "ticket_count": o.tickets.count(),
        "train_number": first_ticket.schedule.train.train_number if first_ticket else "",
        "from_station": first_ticket.from_station.name if first_ticket else "",
        "to_station": first_ticket.to_station.name if first_ticket else "",
        "depart_time": depart_time,
        "arrive_time": arrive_time,
        "travel_date": first_ticket.schedule.run_date if first_ticket else "",
        "tickets": [_ticket_dict(t) for t in o.tickets.all()],
    }


# 避免循环导入
from django.db.models import F as models_F  # noqa: E402
