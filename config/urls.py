from django.contrib import admin
from django.contrib.auth import views as auth_views
from django.urls import include, path
from django.views.generic import RedirectView, TemplateView

from apps.interventions.views import worker_home
from apps.workers.forms import WorkerAuthenticationForm
from apps.workers.views import worker_signup

urlpatterns = [
    path("", RedirectView.as_view(pattern_name="worker_home", permanent=False)),
    path("app/", worker_home, name="worker_home"),
    path("admin/", admin.site.urls),
    path(
        "accounts/login/",
        auth_views.LoginView.as_view(
            authentication_form=WorkerAuthenticationForm,
            template_name="registration/login.html",
        ),
        name="login",
    ),
    path("accounts/logout/", auth_views.LogoutView.as_view(), name="logout"),
    path("accounts/signup/", worker_signup, name="worker_signup"),
    path("interventions/", include("apps.interventions.urls")),
    path("reports/", include("apps.reports.urls")),
    path(
        "manifest.json",
        TemplateView.as_view(
            template_name="base/manifest.json",
            content_type="application/manifest+json",
        ),
        name="manifest",
    ),
]
