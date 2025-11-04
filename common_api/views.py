from django.shortcuts import render

from rest_framework import viewsets, permissions
from .models import VehicleType, Airport, Language, Airline
from .serializers import (
    VehicleTypeSerializer, AirportSerializer, 
    LanguageSerializer, AirlineSerializer
)

# ReadOnlyModelViewSet: Sadece listeleme ve detay görmeye izin verir (Create/Update/Delete yok)
class VehicleTypeViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = VehicleType.objects.all()
    serializer_class = VehicleTypeSerializer
    # Ortak bilgilere herkesin (giriş yapmadan) erişmesine izin ver 
    permission_classes = [permissions.AllowAny] 

class AirportViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Airport.objects.all()
    serializer_class = AirportSerializer
    permission_classes = [permissions.AllowAny]

class LanguageViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Language.objects.all()
    serializer_class = LanguageSerializer
    permission_classes = [permissions.AllowAny]

class AirlineViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Airline.objects.all()
    serializer_class = AirlineSerializer
    permission_classes = [permissions.AllowAny]