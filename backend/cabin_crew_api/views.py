from django.shortcuts import render
from rest_framework import viewsets
from .models import CabinAttendant
from .serializers import CabinAttendantSerializer
from django_filters.rest_framework import DjangoFilterBackend

class CabinAttendantViewSet(viewsets.ModelViewSet):
    queryset = CabinAttendant.objects.all()
    serializer_class = CabinAttendantSerializer
    
    # "Ana Sistem"in mürettebat seçebilmesi için filtreleme ekleyelim
    filter_backends = [DjangoFilterBackend]
    filterset_fields = ['attendant_type', 'vehicle_restrictions', 'languages']
