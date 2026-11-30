from django.contrib import messages
from django.db.models import Q
from django.shortcuts import redirect, render

from .forms import BookingForm
from .models import Booking, Destination, Package


def home(request):
    q = request.GET.get("q", "").strip()
    destinations = Destination.objects.all()
    if q:
        destinations = destinations.filter(Q(name__icontains=q) | Q(region__icontains=q))
    context = {
        "q": q,
        "destinations": destinations,
        "packages": Package.objects.all()[:2],
        "stats": {
            "destinations": Destination.objects.count(),
            "packages": Package.objects.count(),
            "requests": Booking.objects.count(),
        },
    }
    return render(request, "travel/home.html", context)


def book(request):
    initial = {"destination": request.GET.get("destination")}
    form = BookingForm(request.POST or None, initial=initial)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Thanks! Your trip request is in and we will email you soon.")
        return redirect("book")
    return render(request, "travel/book.html", {"form": form})
