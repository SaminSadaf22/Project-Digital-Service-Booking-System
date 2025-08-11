    # services/views.py

from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, logout # Import login/logout functions
from django.contrib.auth.decorators import login_required, user_passes_test # For access control
from django.contrib import messages # For displaying messages to the user
from django.db.models import Q # For complex queries in history/dashboard

from .forms import CustomUserCreationForm, BookingForm # Import your custom forms
from .models import Service, Booking, CustomUser # Import your models
from django.utils import timezone # For current time in booking validation
from datetime import timedelta # For time calculations

    # --- Helper Functions for Access Control ---
    # These functions check user roles for decorators

def is_admin(user):
        # Check if the user is an admin
        return user.is_authenticated and user.is_admin

def is_customer(user):
        # Check if the user is a customer
        return user.is_authenticated and user.is_customer

    # --- Public Views ---

    # Home Page (Landing Page - NFR-02: intuitive, user-friendly, mobile responsive)
def home(request):
        # Fetches a few services to display on the landing page
        # You can customize how many services to show or filter them.
        featured_services = Service.objects.all()[:4] # Get first 4 services
        return render(request, 'home.html', {'featured_services': featured_services})

    # User Registration (FR-01)
def register(request):
        if request.method == 'POST':
            form = CustomUserCreationForm(request.POST)
            if form.is_valid():
                user = form.save(commit=False) # Save the user object, but don't commit to DB yet
                user.is_customer = True # <--- THIS MUST BE TRUE
                user.is_admin = False # <--- THIS MUST BE FALSE for regular users
                user.save() # <--- NOW SAVE THE USER TO THE DATABASE
                login(request, user) # Log the user in immediately after registration
                messages.success(request, 'Registration successful and you are now logged in!')
                return redirect('dashboard') # Redirect to dashboard after successful registration
            else:
                # If form is not valid, add error messages
                for field, errors in form.errors.items():
                    for error in errors:
                        messages.error(request, f"Error in {field}: {error}")
        else:
            form = CustomUserCreationForm()
        return render(request, 'register.html', {'form': form})

    # User Login is handled by Django's built-in LoginView in urls.py

    # User Logout is handled by Django's built-in LogoutView in urls.py

    # Service List (FR-04)
def service_list(request):
        services = Service.objects.all() # Get all available services
        return render(request, 'service_list.html', {'services': services})

    # --- Authenticated User Views (Customer Specific) ---

    # Booking a Service (FR-05)
@login_required # Only authenticated users can access this view
@user_passes_test(is_customer, login_url='login') # Only customers can access
def book_service(request, service_id):
        service = get_object_or_404(Service, pk=service_id) # Get the specific service or 404
        if request.method == 'POST':
            form = BookingForm(request.POST)
            if form.is_valid():
                booking = form.save(commit=False) # Don't save yet, need to add customer
                booking.customer = request.user # Assign the current logged-in user as customer
                # Basic validation: ensure booking time is in the future
                if booking.booking_date_time < timezone.now() + timedelta(minutes=10): # At least 10 mins in future
                    messages.error(request, 'Booking time must be in the future.')
                else:
                    booking.save() # Save the booking
                    messages.success(request, f'Your booking for {service.name} has been placed!')
                    # TODO: Implement email notification (FR-06) here later
                    return redirect('booking_history') # Redirect to booking history
            else:
                for field, errors in form.errors.items():
                    for error in errors:
                        messages.error(request, f"Error in {field}: {error}")
        else:
            # Pre-fill the service field if coming from a service detail page
            form = BookingForm(initial={'service': service})
        return render(request, 'book_service.html', {'form': form, 'service': service})

    # User Dashboard (FR-07)
@login_required
@user_passes_test(is_customer, login_url='login')
def dashboard(request):
        # Get upcoming bookings for the current customer
        upcoming_bookings = Booking.objects.filter(
            customer=request.user,
            booking_date_time__gte=timezone.now() # Bookings from now onwards
        ).order_by('booking_date_time')

        # Get past bookings for the current customer
        past_bookings = Booking.objects.filter(
            customer=request.user,
            booking_date_time__lt=timezone.now() # Bookings before now
        ).order_by('-booking_date_time')

        return render(request, 'dashboard.html', {
            'upcoming_bookings': upcoming_bookings,
            'past_bookings': past_bookings
        })

    # Booking History (FR-07)
@login_required
@user_passes_test(is_customer, login_url='login')
def booking_history(request):
        # Get all bookings for the current customer, ordered by most recent first
        all_bookings = Booking.objects.filter(customer=request.user).order_by('-booking_date_time')
        return render(request, 'booking_history.html', {'bookings': all_bookings})

    # --- Admin Views (FR-08, FR-09) ---
    # For now, most admin management (add/edit/delete services, change booking status)
    # will be handled via the Django Admin Panel (http://127.0.0.1:8000/admin/)
    # If a custom admin dashboard is required, views for it would go here.

    # Example of an admin-only view (not yet linked in urls.py, just for illustration)
@login_required
@user_passes_test(is_admin, login_url='login')
def admin_dashboard(request):
        total_services = Service.objects.count()
        total_bookings = Booking.objects.count()
        pending_bookings = Booking.objects.filter(status='Pending').count()
        # You can add more statistics here
        return render(request, 'admin_dashboard.html', {
            'total_services': total_services,
            'total_bookings': total_bookings,
            'pending_bookings': pending_bookings
        })
    