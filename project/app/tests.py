from datetime import date, timedelta, time

from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse

from .models import BanquetHall, Booking, Hall


def make_venue(owner, name="River Hall"):
    return BanquetHall.objects.create(owner=owner, name=name)


def make_room(venue, name="Большой зал", capacity=100, price=50000):
    return Hall.objects.create(
        banquet_hall=venue, name=name, capacity=capacity, price_per_hour=price
    )


def booking_payload(**overrides):
    payload = {
        "client_name": "Иван",
        "client_phone": "+77770001122",
        "people_count": "10",
        "time": "18:30",
        "note": "",
    }
    payload.update(overrides)
    return payload


def future_date(days=30):
    return date.today() + timedelta(days=days)


class PublicFlowTests(TestCase):
    """E2E: публичный каталог банкетных залов."""

    def setUp(self):
        owner, _ = User.objects.get_or_create(username="admin")
        self.venue = make_venue(owner)
        self.room = make_room(self.venue, capacity=80)
        make_room(self.venue, name="Малый зал", capacity=30)

    def test_root_redirects_to_halls(self):
        resp = self.client.get("/")
        self.assertEqual(resp.status_code, 302)
        self.assertIn("halls", resp.url)

    def test_halls_list_shows_venues(self):
        resp = self.client.get(reverse("halls_list"))
        self.assertEqual(resp.status_code, 200)
        self.assertContains(resp, "River Hall")

    def test_banquet_hall_detail_shows_rooms(self):
        resp = self.client.get(reverse("banquet_hall_detail", args=[self.venue.id]))
        self.assertEqual(resp.status_code, 200)
        self.assertContains(resp, "Большой зал")
        self.assertContains(resp, "Малый зал")
        self.assertContains(resp, "80 гостей")

    def test_banquet_hall_404_for_missing(self):
        self.assertEqual(
            self.client.get(reverse("banquet_hall_detail", args=[9999])).status_code, 404
        )


class CalendarFlowTests(TestCase):
    """E2E: публичный календарь зала."""

    def setUp(self):
        owner, _ = User.objects.get_or_create(username="admin")
        self.room = make_room(make_venue(owner))

    def test_calendar_page_loads(self):
        resp = self.client.get(reverse("calendar", args=[self.room.id]))
        self.assertEqual(resp.status_code, 200)
        self.assertContains(resp, "Большой зал")

    def test_calendar_specific_month_loads(self):
        resp = self.client.get(reverse("calendar_specific", args=[self.room.id, 2026, 1]))
        self.assertEqual(resp.status_code, 200)

    def test_calendar_shows_booked_day(self):
        Booking.objects.create(
            hall=self.room,
            date=date(2026, 1, 15),
            time=time(18, 0),
            client_name="Иван",
            client_phone="+77770001122",
            people_count=10,
        )
        resp = self.client.get(reverse("calendar_specific", args=[self.room.id, 2026, 1]))
        self.assertContains(resp, "booked")

    def test_calendar_404_for_missing(self):
        self.assertEqual(self.client.get(reverse("calendar", args=[9999])).status_code, 404)


class BookingFlowTests(TestCase):
    """E2E: гость бронирует зал без аккаунта."""

    def setUp(self):
        owner, _ = User.objects.get_or_create(username="admin")
        self.room = make_room(make_venue(owner), capacity=100)
        self.d = future_date()

    def test_book_page_loads(self):
        resp = self.client.get(
            reverse("book", args=[self.room.id, self.d.year, self.d.month, self.d.day])
        )
        self.assertEqual(resp.status_code, 200)
        self.assertContains(resp, "client_name")
        self.assertContains(resp, "time")

    def test_book_creates_booking(self):
        resp = self.client.post(
            reverse("book", args=[self.room.id, self.d.year, self.d.month, self.d.day]),
            booking_payload(),
        )
        self.assertEqual(resp.status_code, 302)
        booking = Booking.objects.get(hall=self.room, date=self.d)
        self.assertEqual(booking.client_name, "Иван")
        self.assertEqual(booking.status, Booking.Status.NEW)

    def test_book_redirects_to_that_month(self):
        resp = self.client.post(
            reverse("book", args=[self.room.id, self.d.year, self.d.month, self.d.day]),
            booking_payload(),
        )
        self.assertIn("/calendar/", resp.url)
        self.assertIn(f"/{self.d.year}/{self.d.month}/", resp.url)

    def test_invalid_date_returns_404(self):
        self.assertEqual(
            self.client.get(reverse("book", args=[self.room.id, 2026, 2, 30])).status_code, 404
        )

    def test_book_on_past_date_returns_404(self):
        yesterday = date.today() - timedelta(days=1)
        resp = self.client.get(
            reverse(
                "book",
                args=[self.room.id, yesterday.year, yesterday.month, yesterday.day],
            )
        )
        self.assertEqual(resp.status_code, 404)

    def test_calendar_hides_past_days_links(self):
        today = date.today()
        resp = self.client.get(
            reverse("calendar_specific", args=[self.room.id, today.year, today.month])
        )
        self.assertContains(resp, "past")

    def test_duplicate_booking_rejected(self):
        Booking.objects.create(
            hall=self.room,
            date=self.d,
            time=time(18, 30),
            client_name="Пётр",
            client_phone="+77770003344",
            people_count=8,
        )
        resp = self.client.post(
            reverse("book", args=[self.room.id, self.d.year, self.d.month, self.d.day]),
            booking_payload(),
        )
        self.assertEqual(resp.status_code, 200)
        self.assertContains(resp, "уже есть бронь")
        self.assertEqual(Booking.objects.filter(hall=self.room, date=self.d).count(), 1)

    def test_people_exceed_capacity_rejected(self):
        resp = self.client.post(
            reverse("book", args=[self.room.id, self.d.year, self.d.month, self.d.day]),
            booking_payload(people_count="150"),
        )
        self.assertEqual(resp.status_code, 200)
        self.assertContains(resp, "вмещает не более")
        self.assertEqual(Booking.objects.count(), 0)

    def test_booking_requires_client_data(self):
        resp = self.client.post(
            reverse("book", args=[self.room.id, self.d.year, self.d.month, self.d.day]),
            {"client_name": "", "client_phone": "", "people_count": "10", "time": "18:30", "note": ""},
        )
        self.assertEqual(resp.status_code, 200)
        self.assertContains(resp, "Обязательное поле")
        self.assertEqual(Booking.objects.count(), 0)
