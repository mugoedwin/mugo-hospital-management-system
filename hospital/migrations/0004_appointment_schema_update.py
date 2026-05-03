# Generated manually to migrate Appointment to doctor-linked booking schema.

import datetime
import django.db.models.deletion
from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ("hospital", "0003_payment"),
    ]

    operations = [
        migrations.RenameField(
            model_name="appointment",
            old_name="appointment_date",
            new_name="date",
        ),
        migrations.AddField(
            model_name="appointment",
            name="status",
            field=models.CharField(default="Pending", max_length=20),
        ),
        migrations.AddField(
            model_name="appointment",
            name="time",
            field=models.TimeField(default=datetime.time(9, 0)),
            preserve_default=False,
        ),
        migrations.AlterField(
            model_name="appointment",
            name="doctor",
            field=models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, to="hospital.doctor"),
        ),
        migrations.AlterField(
            model_name="appointment",
            name="phone",
            field=models.CharField(max_length=20),
        ),
        migrations.RemoveField(
            model_name="appointment",
            name="email",
        ),
        migrations.RemoveField(
            model_name="appointment",
            name="message",
        ),
    ]
