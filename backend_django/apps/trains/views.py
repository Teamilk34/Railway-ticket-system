"""trains app 视图：车站列表、列车列表（供前端选择用）。"""
from __future__ import annotations

from rest_framework.response import Response
from rest_framework.views import APIView

from .models import Station, Train, TrainStop


class StationListView(APIView):
    authentication_classes = []
    permission_classes = []

    def get(self, request):
        keyword = request.GET.get("keyword", "").strip()
        stations = Station.objects.filter(is_active=True)
        if keyword:
            from django.db.models import Q
            stations = stations.filter(
                Q(name__icontains=keyword) |
                Q(pinyin__icontains=keyword) |
                Q(city__icontains=keyword)
            )
        stations = stations.order_by("id")
        return Response([_station_dict(s) for s in stations])


class TrainListView(APIView):
    authentication_classes = []
    permission_classes = []

    def get(self, request):
        trains = Train.objects.filter(is_active=True).order_by("train_number")
        result = []
        for t in trains:
            stops = (
                TrainStop.objects
                .filter(train=t)
                .select_related("station")
                .order_by("stop_order")
            )
            result.append(_train_dict(t, list(stops)))
        return Response(result)


class TrainDetailView(APIView):
    authentication_classes = []
    permission_classes = []

    def get(self, request, pk):
        try:
            train = Train.objects.get(id=pk)
        except Train.DoesNotExist:
            from apps.core.utils import not_found
            return not_found("列车不存在")
        stops = (
            TrainStop.objects
            .filter(train=train)
            .select_related("station")
            .order_by("stop_order")
        )
        return Response(_train_dict(train, list(stops)))


# ─── 辅助 ────────────────────────────────────────────────────────────

def _station_dict(s: Station) -> dict:
    return {
        "id": s.id,
        "name": s.name,
        "pinyin": s.pinyin,
        "city": s.city,
        "province": s.province,
        "station_code": s.station_code,
    }


def _stop_dict(s: TrainStop) -> dict:
    return {
        "id": s.id,
        "station_id": s.station_id,
        "station_name": s.station.name,
        "stop_order": s.stop_order,
        "arrive_time": s.arrive_time,
        "depart_time": s.depart_time,
        "arrive_day_offset": s.arrive_day_offset,
        "depart_day_offset": s.depart_day_offset,
        "distance_km": s.distance_km,
    }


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
