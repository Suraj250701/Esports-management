from django.urls import path
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView

from Signup import views as signup_view
from . import views

urlpatterns = [
    # Site pages
    path("", views.home, name="home"),
    path("players/", signup_view.players, name="players"),
    path("tournament/", views.tours, name="tour"),
    path("tournament/add/", views.add_tours, name="add_tour"),
    path("tournament/<int:id>/edit/", views.edit_tours, name="tour_id"),
    path("tournament/<int:id>/delete/", views.del_tours, name="del_tours"),

    # Auth pages
    path("login/", signup_view.custom_login, name="login"),
    path("player-login/", signup_view.player_login, name="player_login"),
    path("player-profile/", signup_view.player_profile, name="player_profile"),
    path("admin_panel/", signup_view.admin_panel, name="admin_panel"),

    # Assistant
    path("assistant/chat/", views.assistant_chat, name="assistant_chat"),

    # JWT API
    path("registers/", views.RegisterView.as_view(), name="register"),
    path("logins/", TokenObtainPairView.as_view(), name="token_obtain_pair"),
    path("token/refresh/", TokenRefreshView.as_view(), name="token_refresh"),
    path("profile/", views.ProfileView.as_view(), name="profile"),
    path("logouts/", views.LogoutView.as_view(), name="api_logout"),
]