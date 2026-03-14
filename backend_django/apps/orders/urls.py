from django.urls import path
from . import views

urlpatterns = [
    path("orders",              views.OrderListView.as_view()),
    path("orders/<int:pk>",     views.OrderDetailView.as_view()),
    path("orders/<int:pk>/refund", views.OrderRefundView.as_view()),
]
