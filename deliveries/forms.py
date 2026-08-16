from django import forms

from .models import Delivery


class DeliveryForm(forms.ModelForm):
    """Sender-facing form to request a new parcel delivery."""

    class Meta:
        model = Delivery
        fields = (
            'pickup_address', 'dropoff_address', 'recipient_name',
            'recipient_phone', 'description', 'size', 'note',
        )
        widgets = {
            'pickup_address': forms.Textarea(attrs={'rows': 2}),
            'dropoff_address': forms.Textarea(attrs={'rows': 2}),
            'description': forms.TextInput(),
            'note': forms.TextInput(attrs={'placeholder': 'Optional instructions'}),
        }
