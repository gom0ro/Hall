from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ("app", "0006_alter_hall_options_alter_booking_hall_and_more"),
    ]

    operations = [
        migrations.AddField(
            model_name="booking",
            name="client_name",
            field=models.CharField(default="", max_length=100, verbose_name="Имя клиента"),
            preserve_default=False,
        ),
        migrations.AddField(
            model_name="booking",
            name="client_phone",
            field=models.CharField(default="", max_length=20, verbose_name="Телефон"),
            preserve_default=False,
        ),
        migrations.AddField(
            model_name="booking",
            name="note",
            field=models.TextField(blank=True, default="", verbose_name="Примечание"),
            preserve_default=False,
        ),
        migrations.RemoveField(
            model_name="booking",
            name="price_per_person",
        ),
        migrations.RemoveField(
            model_name="booking",
            name="user",
        ),
    ]
