from django.contrib import messages
from django.shortcuts import redirect, render
from django.conf import settings
from django.contrib.auth import authenticate
from django.contrib.auth import login as auth_login
from django.contrib.auth import logout as auth_logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth import update_session_auth_hash
from django.contrib.auth.models import User
from django.core.mail import send_mail
from django.utils import timezone
from django.utils.http import url_has_allowed_host_and_scheme

from .models import Booking, Room, Profile, Facility

import uuid
import hmac
import hashlib
import base64
from datetime import timedelta
from django.db import transaction


# =========================
# HOME
# =========================

def home(request):
    featured_rooms = Room.objects.all()[:4]
    return render(
        request,
        "lodge/home.html",
        {"featured_rooms": featured_rooms}
    )


# =========================
# ABOUT
# =========================

def about(request):
    return render(request, "lodge/about.html")


# =========================
# ROOMS
# =========================

def rooms(request):

    rooms = Room.objects.all()
    facilities = Facility.objects.all()

    return render(
        request,
        "lodge/rooms.html",
        {
            "rooms": rooms,
            "facilities": facilities
        }
    )


# =========================
# MY BOOKINGS
# =========================

@login_required
def my_bookings(request):

    my_bookings = Booking.objects.filter(
        user=request.user
    )

    return render(
        request,
        "lodge/my_bookings.html",
        {
            "bookings": my_bookings
        }
    )


# =========================
# CANCEL A BOOKING
# =========================

@login_required
def cancel_booking(request, booking_id):
    if request.method != "POST":
        return redirect("my_bookings")

    with transaction.atomic():
        booking = Booking.objects.select_for_update().filter(
            id=booking_id,
            user=request.user,
            status="confirmed"
        ).first()

        if booking is None:
            messages.error(request, "This booking cannot be cancelled.")
            return redirect("my_bookings")

        if booking.check_in and booking.check_in.date() < timezone.localdate():
            messages.error(request, "A booking that has already started cannot be cancelled online.")
            return redirect("my_bookings")

        booking.status = "cancelled"
        booking.save(update_fields=["status"])

        room = Room.objects.select_for_update().get(id=booking.room_id)
        room.available_rooms = min(room.total_rooms, room.available_rooms + 1)
        room.save(update_fields=["available_rooms"])

    messages.success(request, "Your booking has been cancelled.")
    return redirect("my_bookings")


# =========================
# PROFILE
# =========================

@login_required
def profile(request):

    user = request.user

    profile, created = Profile.objects.get_or_create(
        user=user,
        defaults={
            "role": "user"
        }
    )

    return render(
        request,
        "lodge/profile.html",
        {
            "user": user,
            "profile": profile
        }
    )


# =========================
# LOGIN
# =========================

def login(request):

    if request.method == "POST":

        username = request.POST.get("username")
        password = request.POST.get("password")
        role = request.POST.get("role")

        # Check role
        if not role:

            return render(
                request,
                "lodge/login.html",
                {
                    "error": "Please select a role."
                }
            )

        # Authenticate user
        user = authenticate(
            request,
            username=username,
            password=password
        )

        if user is None:

            return render(
                request,
                "lodge/login.html",
                {
                    "error": "Invalid username or password."
                }
            )

        # =========================
        # ADMIN LOGIN
        # =========================

        if role == "admin":

            if not user.is_superuser:

                return render(
                    request,
                    "lodge/login.html",
                    {
                        "error": "You are not authorized as Admin."
                    }
                )

            auth_login(request, user)

            return redirect("admin_dashboard")

        # =========================
        # USER LOGIN
        # =========================

        elif role == "user":

            if user.is_superuser:

                return render(
                    request,
                    "lodge/login.html",
                    {
                        "error": "This account is an Admin account. Please select Admin."
                    }
                )

            profile, created = Profile.objects.get_or_create(
                user=user,
                defaults={
                    "role": "user"
                }
            )

            if profile.role != "user":

                return render(
                    request,
                    "lodge/login.html",
                    {
                        "error": "This account is not a User account."
                    }
                )

            auth_login(request, user)

            next_url = request.POST.get("next") or request.GET.get("next")
            if next_url and url_has_allowed_host_and_scheme(
                next_url,
                allowed_hosts={request.get_host()},
                require_https=request.is_secure()
            ):
                return redirect(next_url)

            if user.email:

                send_mail(
                    "Lodge Stay - Successful Login",

                    f"Hello {user.first_name},\n\n"
                    "You have successfully logged in to your Lodge Stay account.\n\n"
                    "Thank you for using Lodge Stay.",

                    settings.DEFAULT_FROM_EMAIL,
                    [user.email],
                    fail_silently=True
                )

            return redirect("home")

    # =========================
    # LOGIN PAGE
    # =========================

    return render(
        request,
        "lodge/login.html"
    )


# =========================
# SIGNUP
# =========================

def signup(request):

    if request.method == "POST":

        first_name = request.POST.get("first_name")
        last_name = request.POST.get("last_name")
        username = request.POST.get("username")
        email = request.POST.get("email")
        password = request.POST.get("password")
        confirm_password = request.POST.get("confirm_password")

        if password != confirm_password:

            return render(
                request,
                "lodge/signup.html",
                {
                    "error": "Passwords do not match."
                }
            )

        if User.objects.filter(
            username=username
        ).exists():

            return render(
                request,
                "lodge/signup.html",
                {
                    "error": "Username already exists."
                }
            )

        user = User.objects.create_user(
            username=username,
            email=email,
            password=password,
            first_name=first_name,
            last_name=last_name
        )

        Profile.objects.create(
            user=user,
            role="user"
        )

        return redirect("login")

    return render(
        request,
        "lodge/signup.html"
    )


# =========================
# LOGOUT
# =========================

def logout(request):

    auth_logout(request)

    return redirect("login")


# =========================
# PAYMENT PAGE
# =========================

@login_required
def payment(request):

    return render(
        request,
        "lodge/payment.html"
    )


# =========================
# ESEWA PAYMENT
# =========================

@login_required
def esewa_payment(request):

    if request.method == "POST":

        room_id = request.POST.get("room_id")

        total_price = request.POST.get(
            "total_price"
        )

        facilities = request.POST.get(
            "facilities",
            ""
        )

        try:

            room = Room.objects.get(
                id=room_id
            )

        except Room.DoesNotExist:

            return redirect("rooms")

        if room.available_rooms <= 0:

            return redirect("rooms")

        transaction_uuid = str(
            uuid.uuid4()
        )

        message = (
            "total_amount=" + str(total_price) +
            ",transaction_uuid=" + transaction_uuid +
            ",product_code=" +
            settings.ESEWA_PRODUCT_CODE
        )

        signature = base64.b64encode(
            hmac.new(
                settings.ESEWA_SECRET_KEY.encode(),
                message.encode(),
                hashlib.sha256
            ).digest()
        ).decode()

        return render(
            request,
            "lodge/esewa_payment.html",
            {
                "amount": total_price,
                "transaction_uuid": transaction_uuid,
                "product_code": settings.ESEWA_PRODUCT_CODE,
                "signature": signature,
                "room_id": room_id,
                "facilities": facilities
            }
        )

    return redirect("rooms")


# =========================
# PAYMENT SUCCESS
# =========================

def payment_success(request):

    return render(
        request,
        "lodge/payment_success.html"
    )


# =========================
# PAYMENT FAILURE
# =========================

def payment_failure(request):

    return render(
        request,
        "lodge/payment_failure.html"
    )


# =========================
# CONFIRM BOOKING
# =========================

# =========================
# CONFIRM BOOKING
# =========================

@login_required
def confirm_booking(request):

    if request.method != "POST":
        return redirect("rooms")

    room_id = request.POST.get("room_id")
    facilities = request.POST.get("facilities", "")
    total_price = request.POST.get("total_price")

    try:
        room = Room.objects.get(id=room_id)
    except Room.DoesNotExist:
        return redirect("rooms")

    # Check availability before booking
    if room.available_rooms <= 0:
        return redirect("rooms")

    check_in = timezone.now()

    check_out = check_in + timedelta(days=1)

    # Create booking
    Booking.objects.create(
        user=request.user,
        room=room,
        facilities=facilities,
        total_price=total_price,
        check_in=check_in,
        check_out=check_out
    )

    # Decrease available rooms
    room.available_rooms = room.available_rooms - 1
    room.save(update_fields=["available_rooms"])

    # Send confirmation email
    if request.user.email:

        send_mail(
            "Lodge Stay - Booking Confirmation",

            f"Hello {request.user.first_name},\n\n"
            "Your room booking at Lodge Stay was successful.\n\n"
            f"Room: {room.get_room_type_display()}\n"
            f"Facilities: {facilities}\n"
            f"Total Amount: Rs. {total_price}\n"
            f"Check-in: {check_in}\n"
            f"Check-out: {check_out}\n\n"
            "Thank you for choosing Lodge Stay.",

            settings.DEFAULT_FROM_EMAIL,
            [request.user.email],
            fail_silently=True
        )

    return redirect("my_bookings")

# =========================
# EDIT PROFILE
# =========================

@login_required
def edit_profile(request):

    user = request.user

    if request.method == "POST":

        user.first_name = request.POST.get(
            "first_name"
        )

        user.last_name = request.POST.get(
            "last_name"
        )

        user.email = request.POST.get(
            "email"
        )

        new_password = request.POST.get(
            "new_password"
        )

        confirm_password = request.POST.get(
            "confirm_password"
        )

        if new_password or confirm_password:

            if new_password != confirm_password:

                return render(
                    request,
                    "lodge/edit_profile.html",
                    {
                        "user": user,
                        "error": "Passwords do not match."
                    }
                )

            user.set_password(
                new_password
            )

            user.save()

            update_session_auth_hash(
                request,
                user
            )

        else:

            user.save()

        return redirect("profile")

    return render(
        request,
        "lodge/edit_profile.html",
        {
            "user": user
        }
    )