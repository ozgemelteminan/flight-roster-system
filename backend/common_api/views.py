from django.shortcuts import render
from rest_framework import viewsets, permissions, generics
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated, AllowAny
from django.contrib.auth.models import User

from .models import VehicleType, Airport, Language, Airline
from .serializers import (
    VehicleTypeSerializer, AirportSerializer, 
    LanguageSerializer, AirlineSerializer, UserSerializer
)

# --- MEVCUT VIEWSETS ---

class VehicleTypeViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = VehicleType.objects.all()
    serializer_class = VehicleTypeSerializer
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

# --- USER INFO VIEW (Yetki Kontrolü İçin) ---

class UserInfoView(APIView):
    """
    Frontend'in "Ben Admin miyim?" sorusuna cevap veren endpoint.
    Giriş yapmış kullanıcının güncel rol bilgilerini veritabanından okur.
    """
    permission_classes = [IsAuthenticated]

    def get(self, request):
        return Response({
            "username": request.user.username,
            "is_superuser": request.user.is_superuser,
            "is_staff": request.user.is_staff
        })

# --- REGISTER VIEW  ---

class RegisterView(generics.CreateAPIView):
    """
    Yeni kullanıcı kaydı oluşturan endpoint.
    Herkesin (Giriş yapmamış kullanıcıların da) erişimine açıktır.
    """
    queryset = User.objects.all()
    permission_classes = (AllowAny,)
    serializer_class = UserSerializer