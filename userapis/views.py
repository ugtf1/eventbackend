from django.contrib.auth import get_user_model
from rest_framework import generics, viewsets, mixins, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated, AllowAny
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView

from .serializers import UserSerializer, RegisterSerializer, RoleUpdateSerializer
from .permissions import IsAdmin

User = get_user_model()

class RegisterView(generics.CreateAPIView):
    queryset = User.objects.all()
    serializer_class = RegisterSerializer
    permission_classes = [AllowAny]


class UserViewSet(mixins.ListModelMixin,
                  mixins.RetrieveModelMixin,
                  mixins.UpdateModelMixin,
                  viewsets.GenericViewSet):
    queryset = User.objects.all().order_by("id")
    serializer_class = UserSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        user = self.request.user
        if user.is_admin:
            return self.queryset
        # Non-admins can only see themselves
        return self.queryset.filter(id=user.id)

    def update(self, request, *args, **kwargs):
        # Prevent non-admins from changing role via standard update
        if not request.user.is_admin and "role" in request.data:
            data = request.data.copy()
            data.pop("role", None)
            request._full_data = data  # not ideal but avoids role update
        return super().update(request, *args, **kwargs)

    @action(detail=True, methods=["patch"], permission_classes=[IsAuthenticated, IsAdmin])
    def role(self, request, pk=None):
        user = self.get_object()
        serializer = RoleUpdateSerializer(instance=user, data=request.data, partial=True, context={"request": request})
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response({"id": user.id, "role": user.role})
