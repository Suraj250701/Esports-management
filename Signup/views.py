from django.contrib.auth.decorators import login_required, user_passes_test
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.hashers import check_password
from Home import views
from .models import Signup
from .forms import RegPlayer
from rest_framework.response import Response
from rest_framework.decorators import api_view
from rest_framework_simplejwt.tokens import RefreshToken
from rest_framework import status
from Home.serializers import PlayerSerializer

def players(request):
    player_list = Signup.objects.all().order_by("userid")
    return render(request, "players.html", {"players": player_list})

@api_view()
def get_players(request):
    players_list = Signup.objects.all().order_by("userid")
    serializer = PlayerSerializer(players_list, many = True)
    return Response({'registered player':serializer.data})

def player_login(request):
    error = None
    if request.method == "POST":
        username = request.POST.get("username", "").strip()
        password = request.POST.get("password", "")
        player = Signup.objects.filter(username__iexact=username).first()
        if player and (check_password(password, player.password) or password == player.password):
            request.session["player_id"] = player.userid
            return redirect("player_profile")
        error = "We couldn't sign you in with those details. Check your username and password."
    return render(request, "player_login_page.html", {"error": error})


def player_profile(request):
    player_id = request.session.get("player_id")
    if not player_id:
        return redirect("player_login")
    player = get_object_or_404(Signup, userid=player_id)
    return render(request, "player_profile.html", {"player": player})

# def login_admin(user):
#     return user.is_authenticated and user.is_superuser



# def custom_login(request):
#     if request.user.is_anonymous:
#         if request.method == "POST":
#             username = request.POST.get("username", "").strip()
#             password = request.POST.get("password", "")
#             user = authenticate(
#                 request,
#                 username=username,
#                 password=password
#             )
#             if user is not None and user.is_superuser:
#                 login(request, user)
#                 return redirect("home")
#             return render(
#                 request,
#                 "home.html",
#                 {"error": "Invalid credentials or superuser access required."}
#             )
#         return render(request, "login.html")
#     else:
#         return redirect("home")

def custom_login(request):
    if request.method == "POST":
        username = request.POST.get("username", "").strip()
        password = request.POST.get("password", "")
        user = authenticate(
            request,
            username=username,
            password=password
        )
        if user is not None and user.is_active and user.is_superuser:
            refresh = RefreshToken.for_user(user)
            response = redirect("home")
            response.set_cookie(
                key="access_token",
                value=str(refresh.access_token),
                httponly=True,
                secure=not request.get_host().startswith("localhost"),
                samesite="Lax",
                max_age=600
            )
            response.set_cookie(
                key="refresh_token",
                value=str(refresh),
                httponly=True,
                secure=not request.get_host().startswith("localhost"),
                samesite="Lax",
                max_age=86400
            )
            return response
        return render(
            request,
            "login.html",
            {"error": "Invalid credentials or superuser access required."}
        )
    return render(request, "login.html")

# @login_required(login_url="/login/")
@user_passes_test(custom_login, login_url="/login/")
def admin_panel(request):
    return render(request, 'admin_panel.html')


# @login_required(login_url="/login/")
@user_passes_test(custom_login, login_url="/login/")
def signup(request):
    if request.method == "POST":
        reg = RegPlayer(request.POST, request.FILES)
        if reg.is_valid():
            reg.save(commit=False)
            reg.user=request.user
            reg.save()
            return redirect('players')
    else:
          reg = RegPlayer()
    return render(request, 'signup.html', {'form':reg})

# @login_required(login_url="/login/")
@user_passes_test(custom_login, login_url="/login/")
def reg_edit(request, id):
    registered_player = get_object_or_404(Signup, pk=id)
    if request.method == "POST":
        reg = RegPlayer(request.POST, request.FILES, instance=registered_player)
        if reg.is_valid():
            reg.save(commit=False)
            reg.user=request.user
            reg.save()
            return redirect('players')
    else:
        reg = RegPlayer(instance=registered_player)
    return render(
        request,
        "signup.html",
        {
            "form": reg,
            "is_edit": True,
            "player": registered_player,
        }
    )

# @login_required(login_url="/login/")
@user_passes_test(custom_login, login_url="/login/")
def reg_del(request, id):
    reg_player = get_object_or_404(Signup, pk=id)
    if request.method == "POST":
        reg_player.delete()
        return redirect('players')
    return render(request, 'players.html', {'form':reg_player})

def logout_view(request):
    logout(request)
    request.session.pop("player_id", None)
    return redirect("home")


