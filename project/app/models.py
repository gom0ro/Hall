from django.contrib.auth.models import User
from django.db import models


class BanquetHall(models.Model):
    """Банкетный зал (площадка): например, «River Hall»."""

    owner = models.ForeignKey(User, on_delete=models.CASCADE, related_name="banquet_halls")
    name = models.CharField(max_length=255, verbose_name="Название банкетного зала")
    address = models.CharField(max_length=255, blank=True, verbose_name="Адрес")
    description = models.TextField(blank=True, verbose_name="Описание")
    whatsapp = models.CharField(max_length=50, blank=True, null=True, verbose_name="WhatsApp")
    instagram = models.CharField(max_length=100, blank=True, null=True, verbose_name="Instagram")
    iframe = models.TextField(blank=True, null=True, verbose_name="iFrame карта")
    photo = models.ImageField(
        upload_to="banquet_halls/", blank=True, null=True, verbose_name="Фото"
    )

    class Meta:
        verbose_name = "Банкетный зал"
        verbose_name_plural = "Банкетные залы"
        ordering = ["name"]

    def __str__(self):
        return self.name


class Hall(models.Model):
    """Зал внутри банкетного зала: большой, малый и т.д."""

    banquet_hall = models.ForeignKey(
        BanquetHall, on_delete=models.CASCADE, related_name="halls", verbose_name="Банкетный зал"
    )
    name = models.CharField(max_length=255, verbose_name="Название зала")
    capacity = models.PositiveIntegerField(verbose_name="Вместимость")
    price_per_hour = models.DecimalField(
        max_digits=10, decimal_places=2, default=0, verbose_name="Цена за час"
    )
    description = models.TextField(blank=True, verbose_name="Описание")
    photo = models.ImageField(upload_to="halls/", blank=True, null=True, verbose_name="Фото")

    class Meta:
        verbose_name = "Зал"
        verbose_name_plural = "Залы"
        ordering = ["name"]

    def __str__(self):
        return f"{self.name} — {self.banquet_hall.name}"


class Booking(models.Model):
    """Бронь зала, оставленная гостем."""

    class Status(models.TextChoices):
        NEW = "new", "Новая"
        CONFIRMED = "confirmed", "Подтверждена"
        PAID = "paid", "Оплачена"
        CANCELLED = "cancelled", "Отменена"

    hall = models.ForeignKey(
        Hall, on_delete=models.CASCADE, related_name="bookings", verbose_name="Зал"
    )
    date = models.DateField(verbose_name="Дата")
    time = models.TimeField(verbose_name="Время")
    client_name = models.CharField(max_length=100, verbose_name="Имя клиента")
    client_phone = models.CharField(max_length=20, verbose_name="Телефон")
    people_count = models.PositiveIntegerField(verbose_name="Количество человек")
    note = models.TextField(blank=True, verbose_name="Примечание")
    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.NEW,
        verbose_name="Статус",
    )

    class Meta:
        verbose_name = "Бронь"
        verbose_name_plural = "Брони"
        ordering = ["-date", "time"]
        constraints = [
            models.UniqueConstraint(
                fields=["hall", "date", "time"],
                name="unique_booking_hall_date_time",
            ),
        ]

    def __str__(self):
        return f"{self.hall.name} · {self.date} {self.time} · {self.client_name}"
