from django.urls import path

from . import views

urlpatterns = [path("callback/", views.USSDCallbackView.as_view(), name="ussd-callback")]
