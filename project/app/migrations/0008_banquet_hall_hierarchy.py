import django.db.models.deletion
from django.db import migrations, models


def create_default_rooms(apps, schema_editor):
    BanquetHall = apps.get_model("app", "BanquetHall")
    Hall = apps.get_model("app", "Hall")
    for banquet_hall in BanquetHall.objects.all():
        capacity = banquet_hall.capacity if banquet_hall.capacity else 50
        Hall.objects.create(
            banquet_hall=banquet_hall,
            name="Основной зал",
            capacity=capacity,
        )


class Migration(migrations.Migration):

    dependencies = [
        ("app", "0007_guest_booking"),
    ]

    operations = [
        migrations.RenameModel(
            old_name="Hall",
            new_name="BanquetHall",
        ),
        migrations.AddField(
            model_name="banquethall",
            name="address",
            field=models.CharField(blank=True, max_length=255, verbose_name="Адрес"),
        ),
        migrations.AddField(
            model_name="banquethall",
            name="description",
            field=models.TextField(blank=True, verbose_name="Описание"),
        ),
        migrations.AddField(
            model_name="banquethall",
            name="photo",
            field=models.ImageField(
                blank=True, null=True, upload_to="banquet_halls/", verbose_name="Фото"
            ),
        ),
        migrations.CreateModel(
            name="Hall",
            fields=[
                (
                    "id",
                    models.BigAutoField(
                        auto_created=True,
                        primary_key=True,
                        serialize=False,
                        verbose_name="ID",
                    ),
                ),
                ("name", models.CharField(max_length=255, verbose_name="Название зала")),
                ("capacity", models.PositiveIntegerField(verbose_name="Вместимость")),
                (
                    "price_per_hour",
                    models.DecimalField(
                        decimal_places=2,
                        default=0,
                        max_digits=10,
                        verbose_name="Цена за час",
                    ),
                ),
                ("description", models.TextField(blank=True, verbose_name="Описание")),
                (
                    "photo",
                    models.ImageField(
                        blank=True, null=True, upload_to="halls/", verbose_name="Фото"
                    ),
                ),
                (
                    "banquet_hall",
                    models.ForeignKey(
                        on_delete=django.db.models.deletion.CASCADE,
                        related_name="halls",
                        to="app.banquethall",
                        verbose_name="Банкетный зал",
                    ),
                ),
            ],
            options={
                "verbose_name": "Зал",
                "verbose_name_plural": "Залы",
                "ordering": ["name"],
            },
        ),
        migrations.RunPython(create_default_rooms, migrations.RunPython.noop),
        migrations.RemoveField(
            model_name="banquethall",
            name="capacity",
        ),
        migrations.RemoveConstraint(
            model_name="booking",
            name="unique_booking_hall_date_time",
        ),
        migrations.RemoveField(
            model_name="booking",
            name="hall",
        ),
        migrations.AddField(
            model_name="booking",
            name="hall",
            field=models.ForeignKey(
                null=True,
                on_delete=django.db.models.deletion.CASCADE,
                related_name="bookings",
                to="app.hall",
                verbose_name="Зал",
            ),
        ),
        migrations.AlterField(
            model_name="booking",
            name="hall",
            field=models.ForeignKey(
                on_delete=django.db.models.deletion.CASCADE,
                related_name="bookings",
                to="app.hall",
                verbose_name="Зал",
            ),
        ),
        migrations.AddConstraint(
            model_name="booking",
            constraint=models.UniqueConstraint(
                fields=["hall", "date", "time"],
                name="unique_booking_hall_date_time",
            ),
        ),
        migrations.AddField(
            model_name="booking",
            name="status",
            field=models.CharField(
                choices=[
                    ("new", "Новая"),
                    ("confirmed", "Подтверждена"),
                    ("paid", "Оплачена"),
                    ("cancelled", "Отменена"),
                ],
                default="new",
                max_length=20,
                verbose_name="Статус",
            ),
        ),
        migrations.AlterModelOptions(
            name="banquethall",
            options={
                "ordering": ["name"],
                "verbose_name": "Банкетный зал",
                "verbose_name_plural": "Банкетные залы",
            },
        ),
        migrations.AlterModelOptions(
            name="booking",
            options={
                "ordering": ["-date", "time"],
                "verbose_name": "Бронь",
                "verbose_name_plural": "Брони",
            },
        ),
    ]
