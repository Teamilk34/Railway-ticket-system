"""trains app 数据模型：Station、Train、TrainStop。"""
from django.db import models


class Station(models.Model):
    id           = models.BigAutoField(primary_key=True)
    name         = models.CharField(max_length=50, unique=True)
    pinyin       = models.CharField(max_length=100, null=True, blank=True)
    city         = models.CharField(max_length=50)
    province     = models.CharField(max_length=50, null=True, blank=True)
    station_code = models.CharField(max_length=10, null=True, blank=True, unique=True)
    is_active    = models.BooleanField(default=True)

    class Meta:
        db_table = "Stations"
        managed  = False


class Train(models.Model):
    id                   = models.BigAutoField(primary_key=True)
    train_number         = models.CharField(max_length=10, unique=True)
    train_type           = models.CharField(max_length=5)
    total_seats_business = models.IntegerField(default=0)
    total_seats_first    = models.IntegerField(default=0)
    total_seats_second   = models.IntegerField(default=0)
    is_active            = models.BooleanField(default=True)

    class Meta:
        db_table = "Trains"
        managed  = False


class TrainStop(models.Model):
    id                = models.BigAutoField(primary_key=True)
    train             = models.ForeignKey(Train, on_delete=models.CASCADE,
                                          related_name="stops", db_column="train_id")
    station           = models.ForeignKey(Station, on_delete=models.CASCADE,
                                          db_column="station_id")
    stop_order        = models.IntegerField()
    arrive_time       = models.CharField(max_length=5, null=True, blank=True)
    depart_time       = models.CharField(max_length=5, null=True, blank=True)
    arrive_day_offset = models.IntegerField(default=0)
    depart_day_offset = models.IntegerField(default=0)
    distance_km       = models.IntegerField(default=0)

    class Meta:
        db_table = "TrainStops"
        managed  = False


class Seat(models.Model):
    id          = models.BigAutoField(primary_key=True)
    train       = models.ForeignKey(Train, on_delete=models.CASCADE,
                                    related_name="seats", db_column="train_id")
    carriage_no = models.IntegerField()
    seat_no     = models.CharField(max_length=5)
    seat_type   = models.CharField(max_length=20)
    window_side = models.CharField(max_length=5, null=True, blank=True)

    class Meta:
        db_table = "Seats"
        managed  = False
