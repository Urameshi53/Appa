from django import forms
from django.contrib.auth.forms import UserCreationForm

from .models import User


class SignUpForm(UserCreationForm):
    """Public registration. Only sender/courier may be self-selected;
    admin accounts are created by staff."""

    email = forms.EmailField(required=False)
    phone = forms.CharField(required=False)
    role = forms.ChoiceField(
        choices=[
            (User.Role.SENDER, 'Sender — I want to send parcels'),
            (User.Role.COURIER, 'Courier — I want to deliver parcels'),
        ],
        widget=forms.RadioSelect,
        initial=User.Role.SENDER,
    )

    class Meta:
        model = User
        fields = ('username', 'email', 'phone', 'role', 'password1', 'password2')
