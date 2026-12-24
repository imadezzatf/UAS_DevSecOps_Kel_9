from django.contrib.auth.models import User
from django.contrib.auth.password_validation import validate_password
from django.db.models import Count, Q
from rest_framework import generics, mixins, permissions, serializers, viewsets
from rest_framework.decorators import action, api_view
from rest_framework.response import Response
from .models import Comment, Ticket

class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ["username", "password"]
        extra_kwargs = {"password": {"write_only": True}}

    def validate_password(self, value):
        validate_password(value)
        return value

    def create(self, data):
        return User.objects.create_user(**data)

class CommentSerializer(serializers.ModelSerializer):
    author = serializers.CharField(source="author.username", read_only=True)

    class Meta:
        model = Comment
        fields = ["id", "author", "body", "created_at"]

class TicketSerializer(serializers.ModelSerializer):
    owner = serializers.CharField(source="owner.username", read_only=True)
    comments = CommentSerializer(many=True, read_only=True)

    class Meta:
        model = Ticket
        fields = ["id", "owner", "title", "description", "category", "priority", "status", "created_at", "comments"]

    def validate_status(self, value):
        if not self.context["request"].user.is_staff:
            raise serializers.ValidationError("Hanya admin yang boleh mengubah status.")
        return value

class Register(generics.CreateAPIView):
    serializer_class = UserSerializer
    permission_classes = [permissions.AllowAny]

def visible(user):
    qs = Ticket.objects.all()
    return qs if user.is_staff else qs.filter(owner=user)

class TicketViewSet(mixins.CreateModelMixin, mixins.ListModelMixin, mixins.RetrieveModelMixin,
                    mixins.UpdateModelMixin, viewsets.GenericViewSet):
    serializer_class = TicketSerializer

    def get_queryset(self):
        qs = visible(self.request.user).select_related("owner").prefetch_related("comments__author")
        q = self.request.query_params.get("q")
        status = self.request.query_params.get("status")
        if q:
            qs = qs.filter(Q(title__icontains=q) | Q(description__icontains=q))
        if status:
            qs = qs.filter(status=status)
        return qs.order_by("-created_at")

    def perform_create(self, serializer):
        serializer.save(owner=self.request.user)

    @action(detail=True, methods=["post"])
    def comment(self, request, pk=None):
        ticket = self.get_object()
        serializer = CommentSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save(ticket=ticket, author=request.user)
        return Response(serializer.data, status=201)

@api_view()
def me(request):
    return Response({"username": request.user.username, "is_staff": request.user.is_staff})

@api_view()
def stats(request):
    rows = visible(request.user).values("status").annotate(total=Count("id"))
    return Response({**{s: 0 for s in Ticket.Status.values}, **{r["status"]: r["total"] for r in rows}})
