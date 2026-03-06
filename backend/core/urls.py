from django.urls import path
from .views import (
    CreateUserView,
    LoginView,
    LogoutView,
    CookieTokenRefreshView,
    SkaterProfileListView,
    SkaterProfileDetailView,
    SponsorListView,
    SponsorDetailView,
)

app_name = "core"

urlpatterns = [
    # Authentication endpoints
    path("register/", CreateUserView.as_view(), name="register"),
    path("login/", LoginView.as_view(), name="login"),
    path("logout/", LogoutView.as_view(), name="logout"),
    path("refresh/", CookieTokenRefreshView.as_view(), name="refresh"),
    # SkaterProfile CRUD endpoints
    path(
        "skater-profiles/", SkaterProfileListView.as_view(), name="skater-profile-list"
    ),
    path(
        "skater-profiles/<uuid:pk>/",
        SkaterProfileDetailView.as_view(),
        name="skater-profile-detail",
    ),
    # Sponsor CRUD endpoints
    path("sponsors/", SponsorListView.as_view(), name="sponsor-list"),
    path("sponsors/<uuid:pk>/", SponsorDetailView.as_view(), name="sponsor-detail"),
]
