from functools import wraps

from django.contrib.auth import authenticate, get_user_model
from django.contrib.auth.hashers import check_password, identify_hasher, make_password
from django.core.exceptions import PermissionDenied
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from rest_framework.decorators import api_view
from rest_framework.response import Response
from rest_framework_simplejwt.exceptions import TokenError
from rest_framework_simplejwt.tokens import AccessToken, RefreshToken

from Home.serializers import PlayerSerializer
from .forms import RegPlayer
from .models import Signup

User = get_user_model()


# ---------- Helpers ----------

def _hash_if_needed(raw):
    """Hash a password unless it is already a Django hash."""
    if not raw:
        return raw
    try:
        identify_hasher(raw)
        return raw
    except ValueError:
        return make_password(raw)


def _user_from_token(token_class, raw_token):
    # Check for None first: AccessToken(None) creates a NEW token
    if not raw_token:
        return None, None
    try:
        token = token_class(raw_token)
        user = User.objects.get(pk=token["user_id"], is_active=True)
        return user, token
    except (TokenError, KeyError, User.DoesNotExist):
        return None, None


def jwt_login_required(view_func):
    @wraps(view_func)
    def wrapped_view(request, *args, **kwargs):
        user, _ = _user_from_token(AccessToken, request.COOKIES.get("access_token"))
        new_access = None

        if user is None:
            user, refresh = _user_from_token(RefreshToken, request.COOKIES.get("refresh_token"))
            if user is None:
                response = redirect("login")
                response.delete_cookie("access_token")
                response.delete_cookie("refresh_token")
                return response
            new_access = str(refresh.access_token)

        if not user.is_superuser:
            raise PermissionDenied

        request.user = user
        response = view_func(request, *args, **kwargs)

        if new_access:
            response.set_cookie(
                "access_token", new_access,
                httponly=True, secure=request.is_secure(),
                samesite="Lax", max_age=600,
            )
        return response
    return wrapped_view


# ---------- Public player pages ----------

def players(request):
    player_list = Signup.objects.all().order_by("userid")
    return render(request, "players.html", {"players": player_list})


@api_view()
def get_players(request):
    players_list = Signup.objects.all().order_by("userid")
    serializer = PlayerSerializer(players_list, many=True)
    return Response({"registered player": serializer.data})


def player_login(request):
    error = None
    if request.method == "POST":
        username = request.POST.get("username", "").strip()
        password = request.POST.get("password", "")
        player = Signup.objects.filter(username__iexact=username).first()

        if player:
            if check_password(password, player.password):
                ok = True
            elif password == player.password:
                # Legacy plaintext password: accept once, then upgrade to a hash.
                player.password = make_password(password)
                player.save(update_fields=["password"])
                ok = True
            else:
                ok = False

            if ok:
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


# ---------- Admin login (JWT cookies) ----------

def custom_login(request):
    if request.method == "POST":
        username = request.POST.get("username", "").strip()
        password = request.POST.get("password", "")
        user = authenticate(request, username=username, password=password)

        if user is not None and user.is_active:
            refresh = RefreshToken.for_user(user)
            response = redirect("home")
            is_secure = request.is_secure()
            response.set_cookie(
                key="access_token",
                value=str(refresh.access_token),
                httponly=True,
                secure=is_secure,
                samesite="Lax",
                max_age=600,
            )
            response.set_cookie(
                key="refresh_token",
                value=str(refresh),
                httponly=True,
                secure=is_secure,
                samesite="Lax",
                max_age=86400,
            )
            return response
        return render(request, "login.html", {"error": "Invalid credentials."})
    return render(request, "login.html")


@jwt_login_required
def admin_panel(request):
    return render(request, "admin_panel.html")


# ---------- Player management (superuser only) ----------

@jwt_login_required
def signup(request):
    if request.method == "POST":
        form = RegPlayer(request.POST, request.FILES)
        if form.is_valid():
            player = form.save(commit=False)
            player.user = request.user                      # remove if Signup has no `user` field
            player.password = _hash_if_needed(player.password)  # remove if Signup has no `password` field
            player.save()
            form.save_m2m()                                 # only matters if the form has M2M fields
            return redirect("players")
    else:
        form = RegPlayer()
    return render(request, "signup.html", {"form": form})


@jwt_login_required
def reg_edit(request, id):
    registered_player = get_object_or_404(Signup, pk=id)
    if request.method == "POST":
        form = RegPlayer(request.POST, request.FILES, instance=registered_player)
        if form.is_valid():
            player = form.save(commit=False)
            player.user = request.user                      # remove if Signup has no `user` field
            player.password = _hash_if_needed(player.password)  # remove if Signup has no `password` field
            player.save()
            form.save_m2m()
            return redirect("players")
    else:
        form = RegPlayer(instance=registered_player)
    return render(
        request,
        "signup.html",
        {
            "form": form,
            "is_edit": True,
            "player": registered_player,
        },
    )


@jwt_login_required
@require_POST
def reg_del(request, id):
    get_object_or_404(Signup, pk=id).delete()
    return redirect("players")


# ---------- Logout ----------

@require_POST
def logout_view(request):
    request.session.pop("player_id", None)
    response = redirect("login")
    response.delete_cookie("access_token")
    response.delete_cookie("refresh_token")
    return response