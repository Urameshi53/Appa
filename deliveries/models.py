from decimal import Decimal

from django.conf import settings
from django.db import models


class Delivery(models.Model):
    """A parcel delivery job: from a sender's pickup point to a recipient.

    Lifecycle:
        REQUESTED -> ACCEPTED -> PICKED_UP -> IN_TRANSIT -> DELIVERED
        (REQUESTED | ACCEPTED) -> CANCELLED
    A courier claims a REQUESTED job from the pool, which assigns it and moves
    it to ACCEPTED; the courier then drives it to DELIVERED.
    """

    class Status(models.TextChoices):
        REQUESTED = 'requested', 'Requested'
        ACCEPTED = 'accepted', 'Accepted'
        PICKED_UP = 'picked_up', 'Picked up'
        IN_TRANSIT = 'in_transit', 'In transit'
        DELIVERED = 'delivered', 'Delivered'
        CANCELLED = 'cancelled', 'Cancelled'

    class Size(models.TextChoices):
        SMALL = 'small', 'Small (up to 2kg)'
        MEDIUM = 'medium', 'Medium (up to 10kg)'
        LARGE = 'large', 'Large (up to 30kg)'

    # Flat price per size, in the app's currency units.
    SIZE_PRICE = {
        Size.SMALL: Decimal('5.00'),
        Size.MEDIUM: Decimal('9.00'),
        Size.LARGE: Decimal('15.00'),
    }

    sender = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='sent_deliveries'
    )
    courier = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL,
        related_name='courier_deliveries', blank=True, null=True,
    )
    status = models.CharField(max_length=12, choices=Status.choices, default=Status.REQUESTED)

    # Parcel + route
    pickup_address = models.TextField()
    dropoff_address = models.TextField()
    recipient_name = models.CharField(max_length=120)
    recipient_phone = models.CharField(max_length=32, blank=True)
    description = models.CharField(max_length=255, help_text='What is in the parcel?')
    size = models.CharField(max_length=10, choices=Size.choices, default=Size.SMALL)
    note = models.CharField(max_length=255, blank=True)

    price = models.DecimalField(max_digits=7, decimal_places=2, default=0)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    accepted_at = models.DateTimeField(blank=True, null=True)
    delivered_at = models.DateTimeField(blank=True, null=True)

    # Allowed forward transitions from each status.
    TRANSITIONS = {
        Status.REQUESTED: {Status.ACCEPTED, Status.CANCELLED},
        Status.ACCEPTED: {Status.PICKED_UP, Status.CANCELLED},
        Status.PICKED_UP: {Status.IN_TRANSIT},
        Status.IN_TRANSIT: {Status.DELIVERED},
        Status.DELIVERED: set(),
        Status.CANCELLED: set(),
    }

    class Meta:
        ordering = ('-created_at',)
        verbose_name_plural = 'deliveries'

    def __str__(self):
        return f'Delivery #{self.pk} ({self.status})'

    def can_transition_to(self, new_status):
        return new_status in self.TRANSITIONS.get(self.status, set())

    @property
    def is_active(self):
        return self.status not in (self.Status.DELIVERED, self.Status.CANCELLED)

    def price_for_size(self):
        return self.SIZE_PRICE.get(self.size, Decimal('0.00'))

    def save(self, *args, **kwargs):
        if not self.price:
            self.price = self.price_for_size()
        super().save(*args, **kwargs)
