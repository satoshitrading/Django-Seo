from django.urls import path

from apps.pages import views

urlpatterns = [
    path("<slug:service_slug>/<slug:location_slug>/", views.service_location_page, name="service_location_page"),
]
