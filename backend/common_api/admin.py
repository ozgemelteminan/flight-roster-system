from django.contrib import admin
from .models import Airport, VehicleType, Language, Airline

admin.site.register(Airport)
admin.site.register(VehicleType)
admin.site.register(Language)
admin.site.register(Airline)