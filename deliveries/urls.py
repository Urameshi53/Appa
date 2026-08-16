from django.urls import path

from . import views
from .models import Delivery

urlpatterns = [
    # Sender
    path('mine/', views.sender_deliveries, name='sender_deliveries'),
    path('new/', views.create_delivery, name='create_delivery'),
    path('<int:pk>/cancel/', views.cancel_delivery, name='cancel_delivery'),

    # Courier
    path('courier/', views.courier_dashboard, name='courier_dashboard'),
    path('<int:pk>/accept/', views.accept_delivery, name='accept_delivery'),
    path('<int:pk>/pickup/', views.update_status,
         {'new_status': Delivery.Status.PICKED_UP}, name='mark_picked_up'),
    path('<int:pk>/transit/', views.update_status,
         {'new_status': Delivery.Status.IN_TRANSIT}, name='mark_in_transit'),
    path('<int:pk>/deliver/', views.update_status,
         {'new_status': Delivery.Status.DELIVERED}, name='mark_delivered'),

    # Admin
    path('manage/', views.admin_deliveries, name='admin_deliveries'),

    # Shared
    path('<int:pk>/', views.delivery_detail, name='delivery_detail'),
]
