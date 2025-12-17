from django_filters import rest_framework as filters
from .models import Pilot

class PilotFilter(filters.FilterSet):
    class Meta:
        model = Pilot
        # Pilot kısıtlamalarına [cite: 50-52] göre filtreleme alanları
        fields = {
            'seniority_level': ['exact'],        # Kıdeme göre (örn: ?seniority_level=senior)
            'vehicle_restriction_id': ['exact'], # Uçak kısıtlamasına göre
            'allowed_range_km': ['gte', 'lte'],  # İzin verilen menzile göre (>=, <=)
            'languages': ['exact'],              # Bildiği dile göre (ID ile)
        }