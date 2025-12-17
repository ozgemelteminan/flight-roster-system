from django.shortcuts import render
from rest_framework import viewsets
from .models import CabinAttendant
from .serializers import CabinAttendantSerializer
from django_filters.rest_framework import DjangoFilterBackend

class CabinAttendantViewSet(viewsets.ModelViewSet):
    queryset = CabinAttendant.objects.all()
    serializer_class = CabinAttendantSerializer
    
    filter_backends = [DjangoFilterBackend]
    filterset_fields = ['attendant_type', 'vehicle_restrictions', 'languages']
