from rest_framework_simplejwt.tokens import AccessToken, RefreshToken

from .views import _user_from_token


def admin_status(request):
    """Expose `jwt_admin` to every template, based on the JWT cookies."""
    user, _ = _user_from_token(AccessToken, request.COOKIES.get("access_token"))
    if user is None:
        # Access token expired (10 min) but refresh token (24 h) is still valid.
        user, _ = _user_from_token(RefreshToken, request.COOKIES.get("refresh_token"))
    return {"jwt_admin": bool(user and user.is_superuser)}