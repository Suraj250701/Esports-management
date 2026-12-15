import json
import logging

from django.core.cache import cache
from django.http import JsonResponse
from django.shortcuts import render, redirect, get_object_or_404
from django.views.decorators.http import require_POST

from rest_framework import generics, status
from rest_framework.decorators import api_view
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework_simplejwt.exceptions import TokenError
from rest_framework_simplejwt.tokens import RefreshToken

from Signup.views import jwt_login_required
from .assistant import answer_question
from .forms import ManageTours
from .models import tour
from .serializers import TourSerializer, RegisterSerializer

logger = logging.getLogger(__name__)


# ---------- API views ----------

class RegisterView(generics.CreateAPIView):
    serializer_class = RegisterSerializer
    permission_classes = [AllowAny]


class ProfileView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        user = request.user
        return Response({
            "message": "Authentication successful",
            "username": user.username,
            "email": user.email,
        })


class LogoutView(APIView):
    # Needs 'rest_framework_simplejwt.token_blacklist' in INSTALLED_APPS
    # (and `python manage.py migrate`), otherwise .blacklist() raises.
    permission_classes = [AllowAny]
    authentication_classes = []

    def post(self, request):
        refresh_token = request.data.get("refresh")
        if not refresh_token:
            return Response(
                {"error": "Refresh token is required"},
                status=status.HTTP_400_BAD_REQUEST,
            )
        try:
            RefreshToken(refresh_token).blacklist()
            return Response(
                {"message": "Logout successful"},
                status=status.HTTP_200_OK,
            )
        except TokenError:
            return Response(
                {"error": "Invalid or expired refresh token"},
                status=status.HTTP_400_BAD_REQUEST,
            )


@api_view()
def tour_api(request):
    tournaments = tour.objects.all()
    serializer = TourSerializer(tournaments, many=True)
    return Response({"tour_data": serializer.data})


# ---------- Page views ----------

def home(request):
    return render(request, "home.html")


def tours(request):
    tournaments = tour.objects.all()
    return render(request, "tournaments.html", {"tour": tournaments})


@jwt_login_required
def add_tours(request):
    if request.method == "POST":
        tour_form = ManageTours(request.POST)
        if tour_form.is_valid():
            new_tour = tour_form.save(commit=False)
            new_tour.user = request.user        # remove if `tour` has no user field
            new_tour.save()
            tour_form.save_m2m()                # only matters if the form has M2M fields
            return redirect("tour")
    else:
        tour_form = ManageTours()
    return render(request, "add_edit_tournament.html", {"form": tour_form})


@jwt_login_required
def edit_tours(request, id):
    registered_tour = get_object_or_404(tour, pk=id)
    if request.method == "POST":
        edit_form = ManageTours(request.POST, instance=registered_tour)
        if edit_form.is_valid():
            updated_tour = edit_form.save(commit=False)
            updated_tour.user = request.user    # remove if `tour` has no user field
            updated_tour.save()
            edit_form.save_m2m()
            return redirect("tour")
    else:
        edit_form = ManageTours(instance=registered_tour)
    return render(
        request,
        "add_edit_tournament.html",
        {
            "form": edit_form,
            "is_edit": True,
            "reg": registered_tour,
        },
    )


@jwt_login_required
@require_POST
def del_tours(request, id):
    get_object_or_404(tour, pk=id).delete()
    return redirect("tour")


# ---------- Floating website assistant ----------

ASSISTANT_RATE_LIMIT = 20       # requests
ASSISTANT_RATE_WINDOW = 60      # seconds
ASSISTANT_MAX_HISTORY = 10      # most recent turns kept


def _assistant_rate_limited(request):
    ident = request.session.session_key or request.META.get("REMOTE_ADDR", "anon")
    key = f"assistant-rate:{ident}"
    if cache.add(key, 1, ASSISTANT_RATE_WINDOW):
        return False
    try:
        return cache.incr(key) > ASSISTANT_RATE_LIMIT
    except ValueError:
        cache.set(key, 1, ASSISTANT_RATE_WINDOW)
        return False


@require_POST
def assistant_chat(request):
    if _assistant_rate_limited(request):
        return JsonResponse(
            {"error": "You're sending messages too quickly. Please wait a moment."},
            status=429,
        )

    try:
        payload = json.loads(request.body or "{}")
    except json.JSONDecodeError:
        return JsonResponse({"error": "Invalid request body."}, status=400)
    if not isinstance(payload, dict):
        return JsonResponse({"error": "Invalid request body."}, status=400)

    message = str(payload.get("message", "")).strip()
    if not message:
        return JsonResponse({"error": "Please enter a question."}, status=400)
    if len(message) > 1000:
        return JsonResponse({"error": "Your question is too long."}, status=400)

    history = payload.get("history")
    if not isinstance(history, list):
        history = []
    history = history[-ASSISTANT_MAX_HISTORY:]

    try:
        answer = answer_question(message, history)
    except Exception:
        logger.exception("assistant_chat failed")
        return JsonResponse(
            {"error": "The assistant is unavailable right now. Please try again shortly."},
            status=500,
        )
    return JsonResponse({"answer": answer})