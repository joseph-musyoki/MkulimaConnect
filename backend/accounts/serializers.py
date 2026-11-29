from django.contrib.auth import get_user_model
from django.contrib.auth.password_validation import validate_password
from rest_framework import serializers
from rest_framework_simplejwt.serializers import TokenObtainPairSerializer

from common.fields import KenyanPhoneField

from . import services
from .models import BuyerProfile, FarmerProfile, TransporterProfile, UserRole

User = get_user_model()


class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ["id", "email", "phone_number", "full_name", "role", "is_active", "date_joined", "last_login"]
        read_only_fields = ["id", "email", "phone_number", "role", "is_active", "date_joined", "last_login"]


class RegisterSerializer(serializers.Serializer):
    email = serializers.EmailField()
    phone_number = KenyanPhoneField()
    full_name = serializers.CharField(max_length=150)
    password = serializers.CharField(write_only=True, style={"input_type": "password"})
    password_confirm = serializers.CharField(write_only=True, style={"input_type": "password"})
    # Administrators are deliberately NOT selectable here.
    role = serializers.ChoiceField(choices=[UserRole.FARMER, UserRole.BUYER, UserRole.TRANSPORTER])
    # Optional profile details (only the ones relevant to the role are kept)
    county = serializers.CharField(required=False, allow_blank=True, max_length=60)
    location = serializers.CharField(required=False, allow_blank=True, max_length=120)
    farm_location = serializers.CharField(required=False, allow_blank=True, max_length=200)
    preferred_produce = serializers.CharField(required=False, allow_blank=True, max_length=200)
    business_name = serializers.CharField(required=False, allow_blank=True, max_length=150)
    business_type = serializers.CharField(required=False, allow_blank=True, max_length=80)
    company_name = serializers.CharField(required=False, allow_blank=True, max_length=150)
    vehicle_type = serializers.CharField(required=False, allow_blank=True, max_length=60)
    vehicle_registration = serializers.CharField(required=False, allow_blank=True, max_length=20)

    PROFILE_KEYS = [
        "county", "location", "farm_location", "preferred_produce", "business_name",
        "business_type", "company_name", "vehicle_type", "vehicle_registration",
    ]

    def validate_email(self, value):
        value = value.strip().lower()
        if User.objects.filter(email=value).exists():
            raise serializers.ValidationError("A user with this email already exists.")
        return value

    def validate_phone_number(self, value):
        if User.objects.filter(phone_number=value).exists():
            raise serializers.ValidationError("A user with this phone number already exists.")
        return value

    def validate(self, attrs):
        if attrs["password"] != attrs["password_confirm"]:
            raise serializers.ValidationError({"password_confirm": "Passwords do not match."})
        validate_password(attrs["password"], user=User(email=attrs["email"], full_name=attrs["full_name"]))
        return attrs

    def create(self, validated_data):
        profile = {k: validated_data.pop(k) for k in self.PROFILE_KEYS if k in validated_data}
        validated_data.pop("password_confirm")
        return services.register_user(profile_data=profile, **validated_data)


class MkulimaTokenObtainPairSerializer(TokenObtainPairSerializer):
    """Adds role information to the JWT and the login response."""

    @classmethod
    def get_token(cls, user):
        token = super().get_token(user)
        token["role"] = user.role
        token["full_name"] = user.full_name
        return token

    def validate(self, attrs):
        attrs[self.username_field] = attrs[self.username_field].lower()
        data = super().validate(attrs)
        data["user"] = UserSerializer(self.user).data
        return data


class FarmerProfileSerializer(serializers.ModelSerializer):
    full_name = serializers.CharField(source="user.full_name", read_only=True)
    phone_number = serializers.CharField(source="user.phone_number", read_only=True)

    class Meta:
        model = FarmerProfile
        fields = ["full_name", "phone_number", "county", "location", "farm_location", "preferred_produce", "alternate_phone"]


class BuyerProfileSerializer(serializers.ModelSerializer):
    full_name = serializers.CharField(source="user.full_name", read_only=True)

    class Meta:
        model = BuyerProfile
        fields = ["full_name", "business_name", "business_type", "county", "location", "contact_phone", "procurement_info"]


class TransporterProfileSerializer(serializers.ModelSerializer):
    full_name = serializers.CharField(source="user.full_name", read_only=True)

    class Meta:
        model = TransporterProfile
        fields = [
            "full_name", "company_name", "contact_phone", "vehicle_type", "vehicle_registration",
            "vehicle_capacity_kg", "service_areas", "is_available",
        ]


class AdminTransporterSerializer(serializers.ModelSerializer):
    id = serializers.IntegerField(source="user.id", read_only=True)
    full_name = serializers.CharField(source="user.full_name", read_only=True)

    class Meta:
        model = TransporterProfile
        fields = ["id", "full_name", "company_name"]
