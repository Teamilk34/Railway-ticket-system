from django.urls import path
from . import views

urlpatterns = [
    # 数据概览
    path("admin/stats",                                   views.StatsView.as_view()),

    # 订单管理
    path("admin/orders",                                  views.AdminOrdersView.as_view()),

    # 用户管理
    path("admin/users",                                   views.UsersView.as_view()),

    # 车站管理
    path("admin/stations",                                views.StationsView.as_view()),

    # 列车管理
    path("admin/trains",                                  views.TrainsView.as_view()),
    path("admin/trains/generate-seats/all",               views.GenerateSeatsAllView.as_view()),
    path("admin/trains/<int:pk>",                         views.TrainDetailView.as_view()),
    path("admin/trains/<int:pk>/stops",                   views.TrainStopsView.as_view()),
    path("admin/trains/<int:pk>/generate-seats",          views.GenerateSeatsView.as_view()),

    # 班次管理
    path("admin/schedules",                               views.AdminSchedulesView.as_view()),
    path("admin/schedules/batch",                         views.AdminSchedulesBatchView.as_view()),
    path("admin/schedules/<int:pk>/cancel",               views.AdminScheduleCancelView.as_view()),
    path("admin/schedules/<int:pk>/restore",              views.AdminScheduleRestoreView.as_view()),
    path("admin/schedules/<int:pk>",                      views.AdminScheduleDeleteView.as_view()),

    # 库存管理
    path("admin/schedules/<int:pk>/inventory",            views.AdminInventoryView.as_view()),
    path("admin/schedules/<int:pk>/inventory/auto",       views.AdminInventoryAutoView.as_view()),
    path("admin/schedules/<int:pk>/inventory/<int:inv_id>", views.AdminInventoryDeleteView.as_view()),
]
