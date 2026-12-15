from django.urls import path

from .views import logout_view, reg_del, reg_edit, signup

urlpatterns = [
    path("", signup, name="signup"),
    path("<int:id>/edit/", reg_edit, name="reg_edit"),
    path("<int:id>/delete/", reg_del, name="reg_delete"),
    path("logout/", logout_view, name="logout"),
]