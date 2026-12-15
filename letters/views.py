from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib.auth import login
from django.contrib.auth.forms import UserCreationForm
from django.utils import timezone

from .models import Letter, Profile


def signup(request):
    if request.method == "POST":
        form = UserCreationForm(request.POST)

        if form.is_valid():
            user = form.save()
            Profile.objects.get_or_create(user=user)
            login(request, user)
            return redirect("home")
    else:
        form = UserCreationForm()

    return render(request, "letters/signup.html", {"form": form})


@login_required
def home(request):
    if request.method == "POST":
        title = request.POST.get("title", "").strip()
        message = request.POST.get("message", "").strip()
        unlock_date = request.POST.get("unlock_date")

        if title and message and unlock_date:
            Letter.objects.create(
                user=request.user,
                title=title,
                message=message,
                unlock_date=unlock_date
            )
            return redirect("home")

    letters = Letter.objects.filter(
        user=request.user
    ).order_by("-created_at")

    return render(request, "letters/home.html", {
        "letters": letters,
        "today": timezone.localdate()
    })


@login_required
def open_letter(request, letter_id):
    letter = get_object_or_404(
        Letter,
        id=letter_id,
        user=request.user
    )

    if letter.unlock_date > timezone.localdate():
        return redirect("home")

    profile, created = Profile.objects.get_or_create(
        user=request.user
    )

    # One month of real time represents approximately one year of ageing.
    letter_age_days = max(
        0,
        (timezone.localdate() - letter.created_at.date()).days
    )

    if letter_age_days <= 3:
        paper_age_class = "paper-fresh"
    elif letter_age_days <= 7:
        paper_age_class = "paper-warm"
    elif letter_age_days <= 14:
        paper_age_class = "paper-yellowed"
    elif letter_age_days <= 21:
        paper_age_class = "paper-aged"
    else:
        paper_age_class = "paper-antique"

    return render(request, "letters/open_letter.html", {
        "letter": letter,
        "profile": profile,
        "paper_age_class": paper_age_class
    })


@login_required
def signature_settings(request):
    profile, created = Profile.objects.get_or_create(
        user=request.user
    )

    if request.method == "POST":
        signature = request.POST.get("signature", "").strip()

        if signature:
            profile.signature = signature[:100]
            profile.save()
            return redirect("signature_settings")

    return render(request, "letters/signature_settings.html", {
        "profile": profile
    })


@login_required
def delete_letter(request, letter_id):
    if request.method == "POST":
        letter = get_object_or_404(
            Letter,
            id=letter_id,
            user=request.user
        )
        letter.delete()

    return redirect("home")
