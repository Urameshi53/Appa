"""Seed Appa with demo users and parcel deliveries.

    python manage.py seed_demo

Creates a sender, a courier, and an admin (all password ``appa1234``) plus a
few deliveries spread across the lifecycle.
"""
from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand
from django.db import transaction
from django.utils import timezone

from deliveries.models import Delivery

User = get_user_model()
PASSWORD = 'appa1234'


class Command(BaseCommand):
    help = 'Seed demo users and deliveries.'

    @transaction.atomic
    def handle(self, *args, **options):
        self.stdout.write('Seeding demo data...')

        sofia = self._user('sofia', User.Role.SENDER, phone='555-0101')
        self._user('carl', User.Role.COURIER, phone='555-0202')
        carl = User.objects.get(username='carl')
        ada = self._user('ada', User.Role.ADMIN, is_staff=True, is_superuser=True)

        # A fresh request waiting in the pool
        self._delivery(
            sofia, size=Delivery.Size.SMALL,
            pickup='12 Baker St, Springfield', dropoff='9 Oak Ave, Springfield',
            recipient='Marcus Lee', desc='Paperback books',
        )
        # One in transit, assigned to Carl
        self._delivery(
            sofia, size=Delivery.Size.MEDIUM,
            pickup='40 Hill Rd, Springfield', dropoff='7 Pine Ct, Shelbyville',
            recipient='Nadia Patel', desc='Boxed kitchen mixer',
            courier=carl, status=Delivery.Status.IN_TRANSIT,
        )
        # A delivered one for history
        self._delivery(
            sofia, size=Delivery.Size.LARGE,
            pickup='1 Market Sq, Springfield', dropoff='88 River Rd, Ogdenville',
            recipient='Tom Rivera', desc='Flat-pack bookshelf',
            courier=carl, status=Delivery.Status.DELIVERED,
        )

        self.stdout.write(self.style.SUCCESS(
            'Done. Users: sofia (sender) / carl (courier) / ada (admin) — password "%s".' % PASSWORD
        ))

    def _user(self, username, role, **extra):
        user, created = User.objects.get_or_create(
            username=username,
            defaults={'role': role, 'email': f'{username}@appa.test', **extra},
        )
        if created:
            user.set_password(PASSWORD)
            user.save()
        return user

    def _delivery(self, sender, *, size, pickup, dropoff, recipient, desc,
                  courier=None, status=Delivery.Status.REQUESTED):
        now = timezone.now()
        Delivery.objects.create(
            sender=sender, courier=courier, status=status, size=size,
            pickup_address=pickup, dropoff_address=dropoff,
            recipient_name=recipient, description=desc,
            accepted_at=now if courier else None,
            delivered_at=now if status == Delivery.Status.DELIVERED else None,
        )
