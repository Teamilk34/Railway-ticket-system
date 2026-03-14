"""schedules app 数据模型：Schedule、SeatInventory。"""
from django.db import models

from apps.trains.models import Train, TrainStop, Station, Seat


class Schedule(models.Model):
    id           = models.BigAutoField(primary_key=True)
    train        = models.ForeignKey(Train, on_delete=models.CASCADE,
                                     related_name="schedules", db_column="train_id")
    run_date     = models.CharField(max_length=10)   # YYYY-MM-DD
    is_cancelled = models.BooleanField(default=False)

    class Meta:
        db_table = "Schedules"
        managed  = False


class SeatInventory(models.Model):
    id              = models.BigAutoField(primary_key=True)
    schedule        = models.ForeignKey(Schedule, on_delete=models.CASCADE,
                                        related_name="inventories", db_column="schedule_id")
    from_stop_order = models.IntegerField()
    to_stop_order   = models.IntegerField()
    seat_type       = models.CharField(max_length=20)
    total_seats     = models.IntegerField()
    available_seats = models.IntegerField()
    price           = models.DecimalField(max_digits=10, decimal_places=2)

    class Meta:
        db_table = "SeatInventory"
        managed  = False
