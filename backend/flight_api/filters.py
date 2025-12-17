from django_filters import rest_framework as filters
from .models import Flight

class FlightFilter(filters.FilterSet):
    class Meta:
        model = Flight
        fields = {
            # --- MEVCUT FİLTRELER (ID Bazlı) ---
            # ?source_airport=1 (ID ile arama)
            'source_airport': ['exact'],
            'destination_airport': ['exact'],
            'vehicle_type': ['exact'],

            # --- FRONTEND (Metin Bazlı) ---
            # İlişkili Airport tablosuna gider ve 'city' alanında arama yapar.
            # 'icontains': Büyük/küçük harf duyarsız, kısmi eşleşme (örn: "stan" yazınca "Istanbul" gelir)
            
            # ?source_airport__city__icontains=istanbul
            'source_airport__city': ['icontains'],
            
            # ?destination_airport__city__icontains=london
            'destination_airport__city': ['icontains'],

            # --- TARİH FİLTRELERİ ---
            # 'date': Tam tarih eşleşmesi (YYYY-MM-DD)
            # 'gte': Büyük eşit (Bundan sonrası)
            # 'lte': Küçük eşit (Bundan öncesi)
            'departure_time': ['exact', 'gte', 'lte', 'date'],
        }