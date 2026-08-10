from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ("app", "0002_booking"),
    ]

    operations = [
        migrations.RenameModel(
            old_name="Halls",
            new_name="SmallHall",
        ),
        migrations.DeleteModel(
            name="Event",
        ),
        migrations.AddConstraint(
            model_name="booking",
            constraint=models.UniqueConstraint(
                fields=["hall", "date", "time"],
                name="unique_booking_hall_date_time",
            ),
        ),
    ]
