import django_filters
from django.db.models import F, Q

from .models import ProduceListing


class ListingFilter(django_filters.FilterSet):
    """Query-string filters, e.g. /listings/?name=tomato&county=machakos&max_price=60"""

    name = django_filters.CharFilter(field_name="name", lookup_expr="icontains")
    category = django_filters.CharFilter(field_name="category__slug")
    county = django_filters.CharFilter(field_name="county", lookup_expr="icontains")
    location = django_filters.CharFilter(method="filter_location")
    min_quantity = django_filters.NumberFilter(method="filter_min_quantity")  # free stock
    min_price = django_filters.NumberFilter(field_name="price_per_unit", lookup_expr="gte")
    max_price = django_filters.NumberFilter(field_name="price_per_unit", lookup_expr="lte")
    available_by = django_filters.DateFilter(field_name="available_from", lookup_expr="lte")
    available_after = django_filters.DateFilter(field_name="available_from", lookup_expr="gte")

    class Meta:
        model = ProduceListing
        fields = ["name", "category", "county", "unit"]

    def filter_location(self, queryset, name, value):
        return queryset.filter(Q(county__icontains=value) | Q(collection_location__icontains=value))

    def filter_min_quantity(self, queryset, name, value):
        return queryset.filter(quantity_available__gte=F("quantity_reserved") + value)
