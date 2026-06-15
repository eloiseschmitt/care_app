from django.contrib.auth import login
from django.db import transaction
from django.shortcuts import redirect, render

from apps.workers.forms import WorkerSignupForm
from apps.workers.models import Worker


@transaction.atomic
def worker_signup(request):
    if request.method == "POST":
        form = WorkerSignupForm(request.POST)
        if form.is_valid():
            user = form.save()
            Worker.objects.create(
                user=user,
                phone_number=form.cleaned_data["phone_number"],
                is_active=True,
            )
            login(request, user)
            return redirect("worker_home")
    else:
        form = WorkerSignupForm()

    return render(request, "registration/signup.html", {"form": form})
