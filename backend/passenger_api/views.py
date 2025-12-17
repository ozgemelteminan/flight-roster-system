from django.shortcuts import render
from rest_framework import viewsets
from .models import Passenger
from .serializers import PassengerSerializer
from django_filters.rest_framework import DjangoFilterBackend

class PassengerViewSet(viewsets.ModelViewSet):
    queryset = Passenger.objects.all()
    serializer_class = PassengerSerializer
    
    # "Ana Sistem"in yolcuları çekebilmesi için filtreleme ekleyelim
    filter_backends = [DjangoFilterBackend]
    filterset_fields = ['flight', 'seat_type', 'seat_number']
