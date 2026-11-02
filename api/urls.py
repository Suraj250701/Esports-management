from django.urls import path
from Home import views as home_view
from Signup import views as player_view

urlpatterns = [
    path("get_tours/", home_view.tour_api),
    path("get_players/", player_view.get_players),
]