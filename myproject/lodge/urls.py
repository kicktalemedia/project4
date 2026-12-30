from django.urls import path
from django.contrib.auth import views as auth_views
from . import views


urlpatterns = [

    # Public landing page
    path(
        '',
        views.home,
        name='home'
    ),

    # Login page
    path(
        'login/',
        views.login,
        name='login'
    ),

    path(
        'about/',
        views.about,
        name='about'
    ),

    path(
        'rooms/',
        views.rooms,
        name='rooms'
    ),

    path(
        'bookings/',
        views.my_bookings,
        name='my_bookings'
    ),

    path(
        'profile/',
        views.profile,
        name='profile'
    ),

    path(
        'signup/',
        views.signup,
        name='signup'
    ),

    path(
        'payment/',
        views.payment,
        name='payment'
    ),

    path(
        'confirm-booking/',
        views.confirm_booking,
        name='confirm_booking'
    ),

    path(
        'esewa_payment/',
        views.esewa_payment,
        name='esewa_payment'
    ),

    path(
        'payment_success/',
        views.payment_success,
        name='payment_success'
    ),

    path(
        'payment_failure/',
        views.payment_failure,
        name='payment_failure'
    ),

    path(
        'bookings/<int:booking_id>/cancel/',
        views.cancel_booking,
        name='cancel_booking'
    ),

    path(
        'edit_profile/',
        views.edit_profile,
        name='edit_profile'
    ),

    path(
        'logout/',
        views.logout,
        name='logout'
    ),

    # Forgot password
    path(
        'forgot-password/',
        auth_views.PasswordResetView.as_view(
            template_name='lodge/forgot_password.html',
            email_template_name='lodge/password_reset_email.html',
            subject_template_name='lodge/password_reset_subject.txt',
            success_url='/password-reset-done/'
        ),
        name='password_reset'
    ),

    path(
        'password-reset-done/',
        auth_views.PasswordResetDoneView.as_view(
            template_name='lodge/password_reset_done.html'
        ),
        name='password_reset_done'
    ),

    path(
        'password-reset-confirm/<uidb64>/<token>/',
        auth_views.PasswordResetConfirmView.as_view(
            template_name='lodge/password_reset_confirm.html',
            success_url='/password-reset-complete/'
        ),
        name='password_reset_confirm'
    ),

    path(
        'password-reset-complete/',
        auth_views.PasswordResetCompleteView.as_view(
            template_name='lodge/password_reset_complete.html'
        ),
        name='password_reset_complete'
    ),

]
