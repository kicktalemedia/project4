from django.db import models
from django.contrib.auth.models import User
import uuid


def generate_booking_code():
    return uuid.uuid4().hex[:12].upper()


class Profile(models.Model):

    ROLE_CHOICES = [
        ('user', 'User'),
        ('admin', 'Admin'),
    ]

    user = models.OneToOneField(
        User,
        on_delete=models.CASCADE
    )

    role = models.CharField(
        max_length=10,
        choices=ROLE_CHOICES,
        default='user'
    )

    def __str__(self):
        return self.user.username


class Facility(models.Model):

    name = models.CharField(
        max_length=100
    )

    price = models.PositiveIntegerField(
        default=0
    )

    def __str__(self):
        return self.name


class Room(models.Model):

    ROOM_TYPES = [
        ('single', 'Single Room'),
        ('double', 'Double Room'),
        ('deluxe', 'Deluxe Room'),
        ('family', 'Family Room'),
    ]

    room_type = models.CharField(
        max_length=20,
        choices=ROOM_TYPES,
        unique=True
    )

    total_rooms = models.PositiveIntegerField(
        default=25
    )

    available_rooms = models.PositiveIntegerField(
        default=25
    )

    price = models.PositiveIntegerField()

    def __str__(self):
        return self.get_room_type_display()


class Booking(models.Model):

    STATUS_CHOICES = [
        ('confirmed', 'Confirmed'),
        ('cancelled', 'Cancelled'),
        ('completed', 'Completed'),
    ]

    booking_code = models.CharField(
        max_length=12,
        unique=True,
        default=generate_booking_code
    )

    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='confirmed'
    )

    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        null=True,
        blank=True
    )

    room = models.ForeignKey(
        Room,
        on_delete=models.CASCADE
    )

    facilities = models.TextField(
        blank=True
    )

    total_price = models.PositiveIntegerField()

    check_in = models.DateTimeField(
        null=True,
        blank=True
    )

    check_out = models.DateTimeField(
        null=True,
        blank=True
    )

    booked_at = models.DateTimeField(
        auto_now_add=True
    )

    def __str__(self):
        return self.room.get_room_type_display()


class Payment(models.Model):

    PAYMENT_METHODS = [
        ('bank', 'Bank Transfer'),
        ('esewa', 'eSewa'),
        ('khalti', 'Khalti'),
    ]

    PAYMENT_STATUS = [
        ('pending', 'Pending'),
        ('verified', 'Verified'),
        ('failed', 'Failed'),
    ]

    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        null=True,
        blank=True
    )

    room = models.ForeignKey(
        Room,
        on_delete=models.CASCADE
    )

    amount = models.PositiveIntegerField()

    payment_method = models.CharField(
        max_length=20,
        choices=PAYMENT_METHODS
    )

    transaction_reference = models.CharField(
        max_length=100,
        blank=True
    )

    facilities = models.TextField(
        blank=True
    )

    status = models.CharField(
        max_length=20,
        choices=PAYMENT_STATUS,
        default='pending'
    )

    created_at = models.DateTimeField(
        auto_now_add=True
    )

    def __str__(self):
        return self.transaction_reference2