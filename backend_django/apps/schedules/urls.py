from django.urls import path
from . import views

urlpatterns = [
    path("schedules/search",            views.ScheduleSearchView.as_view()),
    path("schedules/today",             views.TodayScheduleView.as_view()),
    path("schedules/<int:pk>",          views.ScheduleDetailView.as_view()),
    path("schedules/<int:pk>/seats",    views.ScheduleSeatMapView.as_view()),
]
