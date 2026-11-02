from .views import reg_edit, reg_del, signup, logout_view
from django.urls import path

urlpatterns = [
    path('', signup, name='signup'),
    path('<int:id>/edit', reg_edit, name='Update'),
    path('<int:id>/delete',reg_del, name='Delete'),
    path("logout/", logout_view, name="logout"),
]