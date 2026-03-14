"""orders app 数据模型：Order、Ticket。"""
from django.db import models

from apps.users.models import User, Passenger
from apps.trains.models import Station, Seat
from apps.schedules.models import Schedule


class Order(models.Model):
    STATUS_CHOICES = [
        ("pending",   "待支付"),
        ("paid",      "已支付"),
        ("cancelled", "已取消"),
        ("refunded",  "已退款"),
    ]

    id           = models.BigAutoField(primary_key=True)
    order_no     = models.CharField(max_length=30, unique=True)
    user         = models.ForeignKey(User, on_delete=models.CASCADE,
                                     related_name="orders", db_column="user_id")
    total_amount = models.DecimalField(max_digits=10, decimal_places=2)
    status       = models.CharField(max_length=20, default="pending", choices=STATUS_CHOICES)
    pay_method   = models.CharField(max_length=20, null=True, blank=True)
    paid_at      = models.DateTimeField(null=True, blank=True)
    created_at   = models.DateTimeField(auto_now_add=True)
    remark       = models.CharField(max_length=500, null=True, blank=True)

    class Meta:
        db_table = "Orders"
        managed  = False


class Ticket(models.Model):
    STATUS_CHOICES = [
        ("valid",    "有效"),
        ("used",     "已使用"),
        ("refunded", "已退票"),
    ]

    id              = models.BigAutoField(primary_key=True)
    order           = models.ForeignKey(Order, on_delete=models.CASCADE,
                                        related_name="tickets", db_column="order_id")
    schedule        = models.ForeignKey(Schedule, on_delete=models.CASCADE,
                                        db_column="schedule_id")
    passenger       = models.ForeignKey(Passenger, on_delete=models.CASCADE,
                                        db_column="passenger_id")
    seat            = models.ForeignKey(Seat, on_delete=models.SET_NULL,
                                        null=True, blank=True, db_column="seat_id")
    from_station    = models.ForeignKey(Station, on_delete=models.CASCADE,
                                        related_name="tickets_from", db_column="from_station_id")
    to_station      = models.ForeignKey(Station, on_delete=models.CASCADE,
                                        related_name="tickets_to", db_column="to_station_id")
    seat_type       = models.CharField(max_length=20)
    price           = models.DecimalField(max_digits=10, decimal_places=2)
    ticket_no       = models.CharField(max_length=30, null=True, blank=True, unique=True)
    status          = models.CharField(max_length=20, default="valid", choices=STATUS_CHOICES)

    class Meta:
        db_table = "Tickets"
        managed  = False
