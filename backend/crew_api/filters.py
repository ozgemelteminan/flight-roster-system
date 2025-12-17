from django_filters import rest_framework as filters
from .models import Pilot

class PilotFilter(filters.FilterSet):
    class Meta:
        model = Pilot
        fields = {
            'seniority_level': ['exact'],        
            'vehicle_restriction_id': ['exact'], 
            'allowed_range_km': ['gte', 'lte'],  
            'languages': ['exact'],              
        }