from django.shortcuts import get_object_or_404
from rest_framework import generics
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework.filters import SearchFilter, OrderingFilter
from rest_framework.pagination import PageNumberPagination
from django_filters.rest_framework import DjangoFilterBackend

from common.permissions import IsFarmer

from . import services
from .filters import ListingFilter
from .models import Category, ProduceListing
from .permissions import IsListingOwnerOrReadOnly
from .serializers import CategorySerializer, ListingSerializer

_RELATED = ("farmer", "category")


class ListingPagination(PageNumberPagination):
    page_size = 20
    page_size_query_param = "page_size"
    max_page_size = 100


class CategoryListView(generics.ListAPIView):
    """GET /api/v1/marketplace/categories/"""
    queryset = Category.objects.filter(is_active=True)
    serializer_class = CategorySerializer
    permission_classes = [AllowAny]
    pagination_class = None


class ListingListCreateView(generics.ListCreateAPIView):
    """GET browse (public, only buyer-visible listings) / POST create (farmers)."""
    serializer_class = ListingSerializer
    filterset_class = ListingFilter
    pagination_class = ListingPagination

    filter_backends = [
        DjangoFilterBackend,
        SearchFilter,
        OrderingFilter,
    ]

    search_fields = [
        "name",
        "description",
        "category__name",
        "county",
        "collection_location",
    ]

    ordering_fields = [
        "price_per_unit",
        "created_at",
        "available_from",
        "quantity_available",
    ]

    def get_permissions(self):
        return [IsFarmer()] if self.request.method == "POST" else [AllowAny()]

    def get_queryset(self):
        return ProduceListing.objects.visible().select_related(*_RELATED)

    def perform_create(self, serializer):
        serializer.instance = services.create_listing(
            farmer=self.request.user,
            **serializer.validated_data,
        )
class ListingDetailView(generics.RetrieveUpdateDestroyAPIView):
    """GET/PUT/PATCH/DELETE one listing. DELETE deactivates rather than erasing history."""
    serializer_class = ListingSerializer
    permission_classes = [IsListingOwnerOrReadOnly]

    def get_permissions(self):
        return [AllowAny()] if self.request.method == "GET" else [IsFarmer(), IsListingOwnerOrReadOnly()]

    def get_queryset(self):
        return ProduceListing.objects.visible_or_owned_by(self.request.user).select_related(*_RELATED)

    def perform_update(self, serializer):
        serializer.instance = services.update_listing(
            listing=serializer.instance, actor=self.request.user, data=serializer.validated_data
        )

    def perform_destroy(self, instance):
        services.deactivate_listing(listing=instance, actor=self.request.user)


class MyListingsView(generics.ListAPIView):
    """GET /api/v1/marketplace/my-listings/ - all of the farmer's listings, any status."""
    serializer_class = ListingSerializer
    permission_classes = [IsFarmer]
    filterset_fields = ["status", "category"]

    def get_queryset(self):
        return ProduceListing.objects.filter(farmer=self.request.user).select_related(*_RELATED)


class _AvailabilityView(APIView):
    permission_classes = [IsFarmer]
    available = True

    def post(self, request, pk):
        listing = get_object_or_404(ProduceListing, pk=pk, farmer=request.user)
        listing = services.set_availability(listing=listing, actor=request.user, available=self.available)
        return Response(ListingSerializer(listing).data)


class MarkUnavailableView(_AvailabilityView):
    """POST /listings/{id}/mark-unavailable/"""
    available = False


class MarkAvailableView(_AvailabilityView):
    """POST /listings/{id}/mark-available/"""
    available = True
