from django.urls import path
from . import views

urlpatterns = [
    path("", views.create_battle, name="create"),
    path("b/<str:token>/share/", views.share, name="share"),
    path("b/<str:token>/", views.defend, name="defend"),
    path("b/<str:token>/result/", views.result, name="result"),
    path("restyle/", views.restyle_view, name="restyle"),
    path("b/<str:token>/report/", views.report, name="report"),
    path("stats/", views.stats, name="stats"),
    path("b/<token>/counter/", views.counter, name="counter"),
]

