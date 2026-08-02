from django.contrib.auth import views as auth_views
from django.urls import path
from django.views.generic import RedirectView

from . import views


urlpatterns = [
    path("", views.landing_view, name="landing"),
    path("habits/", views.dashboard_view, name="dashboard"),
    path("dashboard/", RedirectView.as_view(pattern_name="dashboard", permanent=False)),
    path("login/", auth_views.LoginView.as_view(template_name="registration/login.html"), name="login"),
    path("signup/", views.signup_view, name="signup"),
    path("logout/", auth_views.LogoutView.as_view(), name="logout"),
    path("habits/add/", views.add_habit, name="add_habit"),
    path("habits/<int:habit_id>/edit/", views.edit_habit, name="edit_habit"),
    path("habits/<int:habit_id>/delete/", views.delete_habit, name="delete_habit"),
    path("habits/<int:habit_id>/complete/", views.mark_habit_done, name="mark_habit_done"),
    path("nutrition/", views.nutrition_lookup, name="nutrition_lookup"),
]
