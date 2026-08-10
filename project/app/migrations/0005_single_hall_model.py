from django.db import migrations, models


def backfill_capacity(apps, schema_editor):
    Hall = apps.get_model("app", "Hall")
    Hall.objects.filter(capacity__isnull=True).update(capacity=0)


def merge_small_halls(apps, schema_editor):
    Hall = apps.get_model("app", "Hall")
    SmallHall = apps.get_model("app", "SmallHall")
    for small in SmallHall.objects.all():
        hall, created = Hall.objects.get_or_create(
            name=small.name,
            defaults={"owner": small.owner, "capacity": small.capacity},
        )
        if not created and hall.capacity == 0:
            hall.capacity = small.capacity
            hall.save()


class Migration(migrations.Migration):

    dependencies = [
        ("app", "0004_alter_booking_options_alter_hall_options_and_more"),
    ]

    operations = [
        migrations.AddField(
            model_name="hall",
            name="capacity",
            field=models.PositiveIntegerField(verbose_name="Вместимость", null=True),
        ),
        migrations.RunPython(backfill_capacity, migrations.RunPython.noop),
        migrations.RunPython(merge_small_halls, migrations.RunPython.noop),
        migrations.DeleteModel(
            name="SmallHall",
        ),
        migrations.AlterField(
            model_name="hall",
            name="capacity",
            field=models.PositiveIntegerField(verbose_name="Вместимость"),
        ),
    ]
