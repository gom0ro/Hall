import calendar as _calendar
from datetime import date

from django.http import Http404
from django.shortcuts import get_object_or_404, redirect, render

from .forms import BookingForm
from .models import BanquetHall, Booking, Hall

MONTHS_RU = [
    "",
    "Январь",
    "Февраль",
    "Март",
    "Апрель",
    "Май",
    "Июнь",
    "Июль",
    "Август",
    "Сентябрь",
    "Октябрь",
    "Ноябрь",
    "Декабрь",
]


def _month_days(year, month):
    """Плоский список дней месяца (None — пустые ячейки календаря)."""
    return [
        day if day != 0 else None
        for week in _calendar.Calendar(firstweekday=0).monthdayscalendar(year, month)
        for day in week
    ]


def _parse_booking_date(year, month, day):
    try:
        return date(year, month, day)
    except ValueError:
        return None


def _past_days(year, month):
    """Дни месяца, которые уже прошли (бронировать нельзя)."""
    today = date.today()
    if year < today.year or (year == today.year and month < today.month):
        return {d for d in _month_days(year, month) if d}
    if year == today.year and month == today.month:
        return set(range(1, today.day))
    return set()


def home(request):
    return redirect("halls_list")


def halls_list(request):
    banquet_halls = BanquetHall.objects.all()
    return render(request, "halls_list.html", {"banquet_halls": banquet_halls})


def banquet_hall_detail(request, banquet_hall_id):
    banquet_hall = get_object_or_404(BanquetHall, id=banquet_hall_id)
    return render(request, "banquet_hall_detail.html", {"banquet_hall": banquet_hall})


def calendar_view(request, hall_id, year=None, month=None):
    hall = get_object_or_404(Hall, id=hall_id)

    today = date.today()
    year = today.year if year is None else int(year)
    month = today.month if month is None else int(month)

    booked_days = Booking.objects.filter(
        hall=hall,
        date__year=year,
        date__month=month,
    ).values_list("date__day", flat=True)

    past_days = _past_days(year, month)

    prev_month, prev_year = (12, year - 1) if month == 1 else (month - 1, year)
    next_month, next_year = (1, year + 1) if month == 12 else (month + 1, year)

    context = {
        "banquet_hall": hall.banquet_hall,
        "hall": hall,
        "halls": hall.banquet_hall.halls.all(),
        "year": year,
        "month": month,
        "month_name": MONTHS_RU[month],
        "prev_month_name": MONTHS_RU[prev_month],
        "next_month_name": MONTHS_RU[next_month],
        "days": _month_days(year, month),
        "booked_days": booked_days,
        "past_days": past_days,
        "prev_month": prev_month,
        "prev_year": prev_year,
        "next_month": next_month,
        "next_year": next_year,
    }
    return render(request, "calendar.html", context)


def book_view(request, hall_id, year, month, day):
    hall = get_object_or_404(Hall, id=hall_id)
    booking_date = _parse_booking_date(year, month, day)
    if booking_date is None:
        raise Http404("Некорректная дата.")
    if booking_date < date.today():
        raise Http404("Нельзя забронировать на прошедшую дату.")

    booked_times = Booking.objects.filter(
        hall=hall, date=booking_date
    ).values_list("time", flat=True)

    form = BookingForm(
        request.POST or None,
        hall=hall,
        booking_date=booking_date,
    )
    if request.method == "POST" and form.is_valid():
        booking = form.save(commit=False)
        booking.hall = hall
        booking.date = booking_date
        booking.save()
        return redirect(
            "calendar_specific",
            hall_id=hall.id,
            year=year,
            month=month,
        )

    context = {
        "hall": hall,
        "banquet_hall": hall.banquet_hall,
        "date": booking_date,
        "booked_times": booked_times,
        "form": form,
    }
    return render(request, "book.html", context)
