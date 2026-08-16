"""URL configuration for the Appa parcel-delivery app."""
from django.contrib import admin
from django.contrib.auth.decorators import login_required
from django.shortcuts import redirect
from django.urls import include, path


def home(request):
    """Land on the dashboard when logged in, otherwise the login page."""
    if request.user.is_authenticated:
        return redirect('dashboard')
    return redirect('login')


urlpatterns = [
    path('', home, name='home'),
    path('admin/', admin.site.urls),
    path('', include('accounts.urls')),
    path('deliveries/', include('deliveries.urls')),
]
