from django_filters import rest_framework as filters
from .models import Flight

class FlightFilter(filters.FilterSet):
    class Meta:
        model = Flight
        # Hangi alanlara göre filtreleme yapılacağını belirtiyoruz
        # [cite: 34, 36, 37, 38] (Uçuş detaylarına göre filtreleme)
        fields = {
            'source_airport_id': ['exact'],      # Tam eşleşme (örn: ?source_airport_id=IST)
            'destination_airport_id': ['exact'], # Tam eşleşme (örn: ?destination_airport_id=ESB)
            'departure_time': ['gte', 'lte', 'date'], # gte (>=), lte (<=), date (tam tarih)
            'vehicle_type_id': ['exact'],      # Uçak tipine göre
        }