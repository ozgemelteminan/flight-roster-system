from django_filters import rest_framework as filters
from .models import Flight

class FlightFilter(filters.FilterSet):
    class Meta:
        model = Flight
        fields = {
            'source_airport': ['exact'],
            'destination_airport': ['exact'],
            'vehicle_type': ['exact'],

            
            'source_airport__city': ['icontains'],
            
            'destination_airport__city': ['icontains'],

            'departure_time': ['exact', 'gte', 'lte', 'date'],
        }