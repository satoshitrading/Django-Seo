from django.urls import path

from apps.pages.views_robots import RobotsTxtView

urlpatterns = [
    path("", RobotsTxtView.as_view(), name="robots_txt"),
]
