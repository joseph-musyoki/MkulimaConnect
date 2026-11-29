from django.contrib import admin

from .models import Category, ProduceListing


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ["name", "slug", "is_active"]
    prepopulated_fields = {"slug": ("name",)}


@admin.register(ProduceListing)
class ProduceListingAdmin(admin.ModelAdmin):
    list_display = ["name", "farmer", "county", "quantity_available", "quantity_reserved", "price_per_unit", "status"]
    list_filter = ["status", "category", "county"]
    search_fields = ["name", "farmer__full_name"]
