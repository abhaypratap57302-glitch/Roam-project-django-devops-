from django import forms

from .models import Booking


class BookingForm(forms.ModelForm):
    class Meta:
        model = Booking
        fields = ["destination", "name", "email", "travel_date", "guests", "message"]
        widgets = {
            "travel_date": forms.DateInput(attrs={"type": "date"}),
            "guests": forms.NumberInput(attrs={"min": 1, "max": 30}),
            "message": forms.Textarea(attrs={"rows": 3}),
        }
