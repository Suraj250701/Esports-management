from django.urls import path
from . import views
from Signup import views as signup_view

urlpatterns = [
    path('', views.home, name='home'),
    path("players/", signup_view.players, name="players"),
    path('tournament/', views.tours, name='tour'),
    path('login/',signup_view.custom_login, name="login"),
    path('player-login/', signup_view.player_login, name='player_login'),
    path('player-profile/', signup_view.player_profile, name='player_profile'),
    path('admin_panel/',signup_view.admin_panel, name='admin_panel'),
    path('tournament/add', views.add_tours, name='add_tour'),
    path('tournament/edit?=#<int:id>', views.edit_tours, name='tour_id'),
    path('tournament/delete?=#<int:id>',views.del_tours, name='del_tours')
]
