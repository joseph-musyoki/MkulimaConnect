from rest_framework import generics, status
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework_simplejwt.exceptions import TokenError
from rest_framework_simplejwt.tokens import RefreshToken
from rest_framework_simplejwt.views import TokenObtainPairView

from . import services
from common.constants import ROLE_TRANSPORTER
from common.permissions import IsAdminRole, IsBuyer, IsFarmer, IsTransporter
from .models import TransporterProfile
from .serializers import (
    AdminTransporterSerializer, BuyerProfileSerializer, FarmerProfileSerializer, MkulimaTokenObtainPairSerializer,
    RegisterSerializer, TransporterProfileSerializer, UserSerializer,
)


class RegisterView(generics.CreateAPIView):
    """POST /api/v1/auth/register/"""
    serializer_class = RegisterSerializer
    permission_classes = [AllowAny]
    throttle_scope = "auth"

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.save()
        return Response(UserSerializer(user).data, status=status.HTTP_201_CREATED)


class LoginView(TokenObtainPairView):
    """POST /api/v1/auth/login/ -> access + refresh tokens + user"""
    serializer_class = MkulimaTokenObtainPairSerializer
    permission_classes = [AllowAny]
    authentication_classes = []
    throttle_scope = "auth"


class LogoutView(APIView):
    """POST /api/v1/auth/logout/  body: {"refresh": "<token>"} - blacklists the refresh token."""
    permission_classes = [IsAuthenticated]

    def post(self, request):
        try:
            RefreshToken(request.data.get("refresh", "")).blacklist()
        except TokenError:
            return Response({"detail": "Invalid or expired refresh token."}, status=status.HTTP_400_BAD_REQUEST)
        return Response(status=status.HTTP_205_RESET_CONTENT)


class MeView(generics.RetrieveUpdateAPIView):
    """GET/PATCH /api/v1/auth/me/ (only full_name is editable)"""
    serializer_class = UserSerializer
    http_method_names = ["get", "patch", "head", "options"]

    def get_object(self):
        return self.request.user


class _ProfileView(generics.RetrieveUpdateAPIView):
    """Shared behaviour: each role reads/updates only its own profile."""

    def get_object(self):
        return services.get_or_create_profile(self.request.user)


class FarmerProfileView(_ProfileView):
    serializer_class = FarmerProfileSerializer
    permission_classes = [IsFarmer]


class BuyerProfileView(_ProfileView):
    serializer_class = BuyerProfileSerializer
    permission_classes = [IsBuyer]


class TransporterProfileView(_ProfileView):
    serializer_class = TransporterProfileSerializer
    permission_classes = [IsTransporter]


class AdminTransporterListView(generics.ListAPIView):
    serializer_class = AdminTransporterSerializer
    permission_classes = [IsAdminRole]

    def get_queryset(self):
        return TransporterProfile.objects.filter(
            user__is_active=True, user__role=ROLE_TRANSPORTER
        ).select_related("user")
