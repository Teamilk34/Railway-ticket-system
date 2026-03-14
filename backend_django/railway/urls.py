from django.urls import include, path
from rest_framework.response import Response
from rest_framework.views import APIView


class HealthView(APIView):
    authentication_classes = []
    permission_classes = []

    def get(self, request):
        return Response({"status": "ok"})


urlpatterns = [
    path("api/health", HealthView.as_view()),
    path("api/", include("apps.users.urls")),
    path("api/", include("apps.trains.urls")),
    path("api/", include("apps.schedules.urls")),
    path("api/", include("apps.orders.urls")),
    path("api/", include("apps.admin_api.urls")),
]
