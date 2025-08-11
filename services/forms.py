    # services/forms.py

from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth import get_user_model
from .models import Service, Booking
from django.forms import DateTimeInput

    # Get the CustomUser model dynamically
CustomUser = get_user_model()

    # Form for User Registration (FR-01)
class CustomUserCreationForm(UserCreationForm):
        class Meta(UserCreationForm.Meta):
            model = CustomUser
            fields = UserCreationForm.Meta.fields + ('email',)

        def __init__(self, *args, **kwargs):
            super().__init__(*args, **kwargs)
            self.fields['email'].required = True

    # Form for Booking a Service (FR-05)
class BookingForm(forms.ModelForm):
        class Meta:
            model = Booking
            fields = ['service', 'booking_date_time']
            widgets = {
                'booking_date_time': DateTimeInput(attrs={'type': 'datetime-local', 'class': 'form-control'}),
                'service': forms.Select(attrs={'class': 'form-control'})
            }

        def __init__(self, *args, **kwargs):
            super().__init__(*args, **kwargs)
            self.fields['service'].queryset = Service.objects.all()
            for field_name, field in self.fields.items():
                if field_name != 'booking_date_time':
                    field.widget.attrs['class'] = 'form-control'

    