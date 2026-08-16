from django.contrib import admin

from .models import Delivery


@admin.register(Delivery)
class DeliveryAdmin(admin.ModelAdmin):
    list_display = ('id', 'sender', 'courier', 'status', 'size', 'price', 'created_at')
    list_filter = ('status', 'size')
    search_fields = ('sender__username', 'courier__username', 'recipient_name')
    readonly_fields = ('created_at', 'updated_at', 'accepted_at', 'delivered_at')
