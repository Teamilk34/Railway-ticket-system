from django.urls import path
from . import views

urlpatterns = [
    path("stations",         views.StationListView.as_view()),
    path("trains",           views.TrainListView.as_view()),
    path("trains/<int:pk>",  views.TrainDetailView.as_view()),
]
