import uuid
from django.db import migrations, models


def generate_booking_code():
    return uuid.uuid4().hex[:12].upper()


class Migration(migrations.Migration):

    dependencies = [
        ('lodge', '0004_facility_booking_check_in_booking_check_out_and_more'),
    ]

    operations = [
        migrations.AddField(
            model_name='booking',
            name='booking_code',
            field=models.CharField(default=generate_booking_code, max_length=12, unique=True),
            preserve_default=True,
        ),
        migrations.AddField(
            model_name='booking',
            name='status',
            field=models.CharField(choices=[('confirmed', 'Confirmed'), ('cancelled', 'Cancelled'), ('completed', 'Completed')], default='confirmed', max_length=20),
        ),
    ]
