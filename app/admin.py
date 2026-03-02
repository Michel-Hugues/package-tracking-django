from django.contrib import admin # type: ignore
from .models import Package,TrackingEvent

admin.site.register(Package)
admin.site.register(TrackingEvent)