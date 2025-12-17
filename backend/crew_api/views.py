from django.shortcuts import render
from rest_framework import viewsets
from django_filters.rest_framework import DjangoFilterBackend
from .models import Pilot
from .serializers import PilotSerializer
from .filters import PilotFilter

class PilotViewSet(viewsets.ModelViewSet):
    queryset = Pilot.objects.all()
    serializer_class = PilotSerializer

    filter_backends = [DjangoFilterBackend] 
    filterset_class = PilotFilter