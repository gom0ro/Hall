from django import forms

from .models import Booking


class BookingForm(forms.ModelForm):
    """Форма создания брони гостем."""

    def __init__(self, *args, hall=None, booking_date=None, **kwargs):
        super().__init__(*args, **kwargs)
        self.hall = hall
        self.booking_date = booking_date

    class Meta:
        model = Booking
        fields = ["client_name", "client_phone", "people_count", "time", "note"]
        widgets = {
            "time": forms.TimeInput(attrs={"type": "time"}),
            "people_count": forms.NumberInput(attrs={"min": "1"}),
            "note": forms.Textarea(attrs={"rows": 3}),
        }

    def clean(self):
        cleaned = super().clean()
        hall = self.hall
        booking_date = self.booking_date
        time = cleaned.get("time")
        people_count = cleaned.get("people_count")

        if hall and booking_date and time:
            if Booking.objects.filter(hall=hall, date=booking_date, time=time).exists():
                self.add_error("time", "На это время уже есть бронь.")

        if hall and people_count and hall.capacity and people_count > hall.capacity:
            self.add_error(
                "people_count",
                f"Зал вмещает не более {hall.capacity} гостей.",
            )

        return cleaned
