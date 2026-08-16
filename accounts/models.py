from django.contrib.auth.models import AbstractUser
from django.db import models


class User(AbstractUser):
    """Platform user. ``role`` decides which dashboard and actions apply.

    Senders request parcel deliveries; couriers fulfil them; admins oversee
    everything (admins are also Django staff for the /admin site).
    """

    class Role(models.TextChoices):
        SENDER = 'sender', 'Sender'
        COURIER = 'courier', 'Courier'
        ADMIN = 'admin', 'Admin'

    role = models.CharField(max_length=10, choices=Role.choices, default=Role.SENDER)
    phone = models.CharField(max_length=32, blank=True)
    # Courier availability toggle, shown on their dashboard.
    is_available = models.BooleanField(default=True)

    def __str__(self):
        return f'{self.username} ({self.role})'

    @property
    def is_sender(self):
        return self.role == self.Role.SENDER

    @property
    def is_courier(self):
        return self.role == self.Role.COURIER

    @property
    def is_admin(self):
        return self.role == self.Role.ADMIN or self.is_staff
