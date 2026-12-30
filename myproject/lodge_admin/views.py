from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User

from lodge.models import Facility, Room, Booking
from django.db.models import Sum


def admin_required(view_func):
    def wrapper(request, *args, **kwargs):

        if not request.user.is_authenticated:
            return redirect('login')

        if not request.user.is_superuser:
            return redirect('home')

        return view_func(request, *args, **kwargs)

    return wrapper


@admin_required
def admin_dashboard(request):

    total_rooms = sum(
        room.total_rooms for room in Room.objects.all()
    )

    available_rooms = sum(
        room.available_rooms for room in Room.objects.all()
    )

    total_bookings = Booking.objects.filter(status="confirmed").count()
    cancelled_bookings = Booking.objects.filter(status="cancelled").count()
    total_revenue = Booking.objects.filter(status="confirmed").aggregate(
        total=Sum("total_price")
    )["total"] or 0

    total_users = User.objects.filter(is_superuser=False).count()

    return render(
        request,
        'lodge_admin/admin_dashboard.html',
        {
            'total_rooms': total_rooms,
            'available_rooms': available_rooms,
            'total_bookings': total_bookings,
            'cancelled_bookings': cancelled_bookings,
            'total_revenue': total_revenue,
            'total_users': total_users,
        }
    )


# =========================
# ROOM MANAGEMENT
# =========================

@admin_required
def room_list(request):

    rooms = Room.objects.all()

    return render(
        request,
        'lodge_admin/room_list.html',
        {
            'rooms': rooms
        }
    )


@admin_required
def add_room(request):

    if request.method == 'POST':

        room_type = request.POST.get('room_type')
        price = request.POST.get('price')
        total_rooms = int(request.POST.get('total_rooms'))

        Room.objects.create(
            room_type=room_type,
            price=price,
            total_rooms=total_rooms,
            available_rooms=total_rooms
        )

        return redirect('room_list')

    return render(
        request,
        'lodge_admin/add_room.html'
    )


@admin_required
def edit_room(request, room_id):

    room = get_object_or_404(Room, id=room_id)

    if request.method == 'POST':

        room.room_type = request.POST.get('room_type')
        room.price = request.POST.get('price')

        total_rooms = int(
            request.POST.get('total_rooms')
        )

        available_rooms = int(
            request.POST.get('available_rooms')
        )

        # Available rooms cannot be greater
        # than total rooms
        if available_rooms > total_rooms:
            available_rooms = total_rooms

        # Available rooms cannot be negative
        if available_rooms < 0:
            available_rooms = 0

        room.total_rooms = total_rooms
        room.available_rooms = available_rooms

        room.save()

        return redirect('room_list')

    return render(
        request,
        'lodge_admin/edit_room.html',
        {
            'room': room
        }
    )


@admin_required
def delete_room(request, room_id):

    room = get_object_or_404(
        Room,
        id=room_id
    )

    if request.method == 'POST':

        room.delete()

        return redirect('room_list')

    return render(
        request,
        'lodge_admin/delete_room.html',
        {
            'room': room
        }
    )


# =========================
# USER MANAGEMENT
# =========================

@admin_required
def user_list(request):

    users = User.objects.prefetch_related(
        'booking_set__room'
    ).select_related(
        'profile'
    ).all()

    return render(
        request,
        'lodge_admin/user_list.html',
        {
            'users': users
        }
    )

@admin_required
def booking_list(request):

    bookings = Booking.objects.select_related(
        'user',
        'room'
    ).all().order_by('-booked_at')

    return render(
        request,
        'lodge_admin/booking_list.html',
        {
            'bookings': bookings
        }
    )

@admin_required
def facility_list(request):

    facilities = Facility.objects.all()

    return render(
        request,
        'lodge_admin/facility_list.html',
        {
            'facilities': facilities
        }
    )

@admin_required
def add_facility(request):

    if request.method == 'POST':

        name = request.POST.get('name')
        price = request.POST.get('price')

        Facility.objects.create(
            name=name,
            price=price
        )

        return redirect('facility_list')

    return render(
        request,
        'lodge_admin/add_facility.html'
    )

@admin_required
def edit_facility(request, facility_id):

    facility = get_object_or_404(
        Facility,
        id=facility_id
    )

    if request.method == 'POST':

        facility.name = request.POST.get('name')
        facility.price = request.POST.get('price')

        facility.save()

        return redirect('facility_list')

    return render(
        request,
        'lodge_admin/edit_facility.html',
        {'facility': facility}
    )


@admin_required
def delete_facility(request, facility_id):

    facility = get_object_or_404(
        Facility,
        id=facility_id
    )

    if request.method == 'POST':

        facility.delete()

        return redirect('facility_list')

    return render(
        request,
        'lodge_admin/delete_facility.html',
        {'facility': facility}
    )

@admin_required
def facility_list(request):

    facilities = Facility.objects.all()

    return render(
        request,
        'lodge_admin/facility_list.html',
        {
            'facilities': facilities
        }
    )

@admin_required
def facility_list(request):

    facilities = Facility.objects.all()

    return render(
        request,
        'lodge_admin/facility_list.html',
        {
            'facilities': facilities
        }
    )


@admin_required
def add_facility(request):

    if request.method == 'POST':

        name = request.POST.get('name')
        price = request.POST.get('price')

        Facility.objects.create(
            name=name,
            price=price
        )

        return redirect('facility_list')

    return render(
        request,
        'lodge_admin/add_facility.html'
    )


@admin_required
def edit_facility(request, facility_id):

    facility = get_object_or_404(
        Facility,
        id=facility_id
    )

    if request.method == 'POST':

        facility.name = request.POST.get('name')
        facility.price = request.POST.get('price')

        facility.save()

        return redirect('facility_list')

    return render(
        request,
        'lodge_admin/edit_facility.html',
        {
            'facility': facility
        }
    )


@admin_required
def delete_facility(request, facility_id):

    facility = get_object_or_404(
        Facility,
        id=facility_id
    )

    if request.method == 'POST':

        facility.delete()

        return redirect('facility_list')

    return render(
        request,
        'lodge_admin/delete_facility.html',
        {
            'facility': facility
        }
    )

def facility_list(request):
    facilities = Facility.objects.all()

    return render(
        request,
        'lodge_admin/facility_list.html',
        {
            'facilities': facilities
        }
    )


def add_facility(request):

    if request.method == 'POST':

        name = request.POST.get('name')
        price = request.POST.get('price')

        Facility.objects.create(
            name=name,
            price=price
        )

        return redirect('facility_list')

    return render(
        request,
        'lodge_admin/add_facility.html'
    )


def edit_facility(request, facility_id):

    facility = get_object_or_404(
        Facility,
        id=facility_id
    )

    if request.method == 'POST':

        facility.name = request.POST.get('name')
        facility.price = request.POST.get('price')

        facility.save()

        return redirect('facility_list')

    return render(
        request,
        'lodge_admin/edit_facility.html',
        {
            'facility': facility
        }
    )


def delete_facility(request, facility_id):

    facility = get_object_or_404(
        Facility,
        id=facility_id
    )

    if request.method == 'POST':

        facility.delete()

        return redirect('facility_list')

    return render(
        request,
        'lodge_admin/delete_facility.html',
        {
            'facility': facility
        }
    )

def facility_list(request):

    facilities = Facility.objects.all()

    return render(
        request,
        'lodge_admin/facility_list.html',
        {
            'facilities': facilities
        }
    )


def add_facility(request):

    if request.method == 'POST':

        name = request.POST.get('name')
        price = request.POST.get('price')

        Facility.objects.create(
            name=name,
            price=price
        )

        return redirect('facility_list')

    return render(
        request,
        'lodge_admin/add_facility.html'
    )


def edit_facility(request, facility_id):

    facility = get_object_or_404(
        Facility,
        id=facility_id
    )

    if request.method == 'POST':

        facility.name = request.POST.get('name')
        facility.price = request.POST.get('price')

        facility.save()

        return redirect('facility_list')

    return render(
        request,
        'lodge_admin/edit_facility.html',
        {
            'facility': facility
        }
    )


def delete_facility(request, facility_id):

    facility = get_object_or_404(
        Facility,
        id=facility_id
    )

    if request.method == 'POST':

        facility.delete()

        return redirect('facility_list')

    return render(
        request,
        'lodge_admin/delete_facility.html',
        {
            'facility': facility
        }
    )

def facility_list(request):

    facilities = Facility.objects.all()

    return render(
        request,
        "lodge_admin/facility_list.html",
        {
            "facilities": facilities
        }
    )


def add_facility(request):

    if request.method == "POST":

        name = request.POST.get("name")
        price = request.POST.get("price")

        Facility.objects.create(
            name=name,
            price=price
        )

        return redirect("facility_list")

    return render(
        request,
        "lodge_admin/add_facility.html"
    )

def user_list(request):

    users = User.objects.filter(
        is_superuser=False
    )

    return render(
        request,
        "lodge_admin/user_list.html",
        {
            "users": users
        }
    )

def delete_user(request, user_id):

    user = get_object_or_404(
        User,
        id=user_id
    )

    if request.method == "POST":

        user.delete()

        return redirect("user_list")

    return render(
        request,
        "lodge_admin/delete_user.html",
        {
            "user": user
        }
    )