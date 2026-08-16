from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.db import transaction
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone

from .forms import DeliveryForm
from .models import Delivery


# --------------------------------------------------------------------- helpers
def _visible_to(user, delivery):
    """Sender owner, assigned courier, or admin may view a delivery."""
    return (
        user.is_admin
        or delivery.sender_id == user.id
        or delivery.courier_id == user.id
    )


# ---------------------------------------------------------------------- sender
@login_required
def sender_deliveries(request):
    deliveries = request.user.sent_deliveries.select_related('courier')
    return render(request, 'deliveries/sender_list.html', {'deliveries': deliveries})


@login_required
def create_delivery(request):
    if not request.user.is_sender:
        raise PermissionDenied('Only senders can request deliveries.')
    if request.method == 'POST':
        form = DeliveryForm(request.POST)
        if form.is_valid():
            delivery = form.save(commit=False)
            delivery.sender = request.user
            delivery.save()  # price derived from size in Model.save
            messages.success(request, f'Delivery #{delivery.pk} requested — {delivery.price} charged.')
            return redirect('delivery_detail', pk=delivery.pk)
    else:
        form = DeliveryForm()
    return render(request, 'deliveries/create.html', {
        'form': form, 'size_price': Delivery.SIZE_PRICE,
    })


@login_required
def cancel_delivery(request, pk):
    delivery = get_object_or_404(Delivery, pk=pk)
    if delivery.sender_id != request.user.id and not request.user.is_admin:
        raise PermissionDenied
    if request.method == 'POST':
        if delivery.can_transition_to(Delivery.Status.CANCELLED):
            delivery.status = Delivery.Status.CANCELLED
            delivery.save(update_fields=['status', 'updated_at'])
            messages.info(request, f'Delivery #{delivery.pk} cancelled.')
        else:
            messages.error(request, 'This delivery can no longer be cancelled.')
    return redirect('delivery_detail', pk=pk)


# --------------------------------------------------------------------- courier
@login_required
def courier_dashboard(request):
    if not request.user.is_courier:
        raise PermissionDenied('Couriers only.')
    my_jobs = request.user.courier_deliveries.select_related('sender').filter(
        status__in=[Delivery.Status.ACCEPTED, Delivery.Status.PICKED_UP, Delivery.Status.IN_TRANSIT]
    )
    available = Delivery.objects.select_related('sender').filter(
        status=Delivery.Status.REQUESTED
    )
    completed = request.user.courier_deliveries.filter(status=Delivery.Status.DELIVERED)
    return render(request, 'deliveries/courier_dashboard.html', {
        'my_jobs': my_jobs, 'available': available, 'completed': completed,
    })


@login_required
def accept_delivery(request, pk):
    if not request.user.is_courier:
        raise PermissionDenied('Couriers only.')
    if request.method == 'POST':
        with transaction.atomic():
            delivery = get_object_or_404(
                Delivery.objects.select_for_update(), pk=pk
            )
            if delivery.status != Delivery.Status.REQUESTED:
                messages.error(request, 'That job has already been taken.')
            else:
                delivery.courier = request.user
                delivery.status = Delivery.Status.ACCEPTED
                delivery.accepted_at = timezone.now()
                delivery.save(update_fields=['courier', 'status', 'accepted_at', 'updated_at'])
                messages.success(request, f'You accepted delivery #{delivery.pk}.')
    return redirect('courier_dashboard')


# Courier-driven forward steps and the status they move to.
COURIER_STEPS = {
    Delivery.Status.PICKED_UP: {'from': Delivery.Status.ACCEPTED, 'verb': 'picked up'},
    Delivery.Status.IN_TRANSIT: {'from': Delivery.Status.PICKED_UP, 'verb': 'in transit'},
    Delivery.Status.DELIVERED: {'from': Delivery.Status.IN_TRANSIT, 'verb': 'delivered'},
}


@login_required
def update_status(request, pk, new_status):
    delivery = get_object_or_404(Delivery, pk=pk)
    if delivery.courier_id != request.user.id:
        raise PermissionDenied('This delivery is assigned to another courier.')
    step = COURIER_STEPS.get(new_status)
    if request.method == 'POST' and step and delivery.can_transition_to(new_status):
        delivery.status = new_status
        if new_status == Delivery.Status.DELIVERED:
            delivery.delivered_at = timezone.now()
        delivery.save(update_fields=['status', 'delivered_at', 'updated_at'])
        messages.success(request, f'Delivery #{delivery.pk} marked {step["verb"]}.')
    else:
        messages.error(request, 'That status change is not allowed.')
    return redirect('courier_dashboard')


# ----------------------------------------------------------------------- admin
@login_required
def admin_deliveries(request):
    if not request.user.is_admin:
        raise PermissionDenied('Admins only.')
    status = request.GET.get('status', '')
    deliveries = Delivery.objects.select_related('sender', 'courier')
    if status:
        deliveries = deliveries.filter(status=status)
    counts = {
        s.value: Delivery.objects.filter(status=s).count()
        for s in Delivery.Status
    }
    return render(request, 'deliveries/admin_list.html', {
        'deliveries': deliveries, 'statuses': Delivery.Status.choices,
        'active_status': status, 'counts': counts, 'total': Delivery.objects.count(),
    })


# ---------------------------------------------------------------------- shared
@login_required
def delivery_detail(request, pk):
    delivery = get_object_or_404(
        Delivery.objects.select_related('sender', 'courier'), pk=pk
    )
    if not _visible_to(request.user, delivery):
        raise PermissionDenied
    # Timeline stages for the progress tracker.
    stages = [
        Delivery.Status.REQUESTED, Delivery.Status.ACCEPTED,
        Delivery.Status.PICKED_UP, Delivery.Status.IN_TRANSIT,
        Delivery.Status.DELIVERED,
    ]
    order = {s: i for i, s in enumerate(stages)}
    current = order.get(delivery.status, -1)
    timeline = [
        {
            'status': s,
            'label': Delivery.Status(s).label,
            'done': i <= current,
            # Connector after this node is filled once the next node is reached.
            'bar_done': i < current,
        }
        for i, s in enumerate(stages)
    ]
    return render(request, 'deliveries/detail.html', {
        'delivery': delivery, 'timeline': timeline,
        'cancelled': delivery.status == Delivery.Status.CANCELLED,
    })
