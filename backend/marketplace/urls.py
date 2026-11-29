from django.urls import path

from . import views

urlpatterns = [
    path("categories/", views.CategoryListView.as_view(), name="category-list"),
    path("listings/", views.ListingListCreateView.as_view(), name="listing-list"),
    path("listings/<int:pk>/", views.ListingDetailView.as_view(), name="listing-detail"),
    path("listings/<int:pk>/mark-unavailable/", views.MarkUnavailableView.as_view(), name="listing-unavailable"),
    path("listings/<int:pk>/mark-available/", views.MarkAvailableView.as_view(), name="listing-available"),
    path("my-listings/", views.MyListingsView.as_view(), name="my-listings"),
]
