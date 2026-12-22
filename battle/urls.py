from django.urls import path
from . import views

urlpatterns = [
    path("", views.create_battle, name="create"),
    path("b/<str:token>/share/", views.share, name="share"),
]