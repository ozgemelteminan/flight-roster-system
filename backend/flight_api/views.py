from django.shortcuts import render
from rest_framework import viewsets, permissions  
from django_filters.rest_framework import DjangoFilterBackend
from .models import Flight
from .serializers import FlightSerializer
from .filters import FlightFilter

# ModelViewSet: Tüm CRUD (Create, Read, Update, Delete) işlemlerine izin verir
class FlightViewSet(viewsets.ModelViewSet):
    queryset = Flight.objects.all()
    serializer_class = FlightSerializer
    
    # Herkesin (giriş yapmamış olsa bile) uçuş listesini görmesine izin ver
    permission_classes = [permissions.AllowAny] 

    # Filtreleme ayarları
    filter_backends = [DjangoFilterBackend] 
    filterset_class = FlightFilter