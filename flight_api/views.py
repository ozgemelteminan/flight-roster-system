from django.shortcuts import render
from rest_framework import viewsets
from .models import Flight
from .serializers import FlightSerializer

# ModelViewSet: Tüm CRUD (Create, Read, Update, Delete) işlemlerine izin verir
class FlightViewSet(viewsets.ModelViewSet):
    queryset = Flight.objects.all()
    serializer_class = FlightSerializer
    # (Daha sonra buraya filtreleme ekleyeceğiz) [cite: 17]
