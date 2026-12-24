from django.conf import settings
from django.http import FileResponse, JsonResponse
from django.urls import path
from rest_framework.routers import SimpleRouter
from rest_framework_simplejwt.views import TokenObtainPairView
from tickets.views import Register, TicketViewSet, me, stats

router = SimpleRouter()
router.register("api/tickets", TicketViewSet, basename="ticket")

urlpatterns = [
    path("", lambda r: FileResponse(open(settings.BASE_DIR / "web/index.html", "rb"))),
    path("health", lambda r: JsonResponse({"status": "ok"})),
    path("api/me", me),
    path("api/stats", stats),
    path("api/register", Register.as_view()),
    path("api/login", TokenObtainPairView.as_view()),
] + router.urls
