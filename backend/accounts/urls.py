from django.urls import path

from .views import (
    BuyerProfileView,
    FarmerProfileView,
    LoginView,
    LogoutView,
    MeView,
    RegisterView,
    AdminTransporterListView,
    TransporterProfileView,
)

app_name = "accounts"

urlpatterns = [
    # Authentication
    path("register/", RegisterView.as_view(), name="register"),
    path("login/", LoginView.as_view(), name="login"),
    path("logout/", LogoutView.as_view(), name="logout"),

    # User account
    path("me/", MeView.as_view(), name="me"),
    path("transporters/", AdminTransporterListView.as_view(), name="transporter-list"),

    # Role-specific profiles
    path("profile/farmer/", FarmerProfileView.as_view(), name="farmer-profile"),
    path("profile/buyer/", BuyerProfileView.as_view(), name="buyer-profile"),
    path("profile/transporter/", TransporterProfileView.as_view(), name="transporter-profile"),
]