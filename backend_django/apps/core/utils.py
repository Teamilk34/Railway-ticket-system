from rest_framework.response import Response


def bad_request(detail: str):
    return Response({"detail": detail}, status=400)


def forbidden(detail: str = "Permission denied"):
    return Response({"detail": detail}, status=403)


def unauthorized(detail: str = "Unauthorized"):
    return Response({"detail": detail}, status=401)


def not_found(detail: str = "Not found"):
    return Response({"detail": detail}, status=404)
