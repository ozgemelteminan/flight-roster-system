"""
URL configuration for cmpe331_project project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/5.2/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""


from django.contrib import admin
from django.urls import path, include 
from rest_framework.routers import DefaultRouter

# Token işlemleri için
from rest_framework_simplejwt.views import (
    TokenObtainPairView,
    TokenRefreshView,
)

# Kendi ViewSet'lerimiz
from common_api.views import (
    VehicleTypeViewSet, AirportViewSet, LanguageViewSet, AirlineViewSet,
    UserInfoView, RegisterView # <-- RegisterView eklendi
)
from flight_api.views import FlightViewSet
from crew_api.views import PilotViewSet
from roster_manager.views import RosterViewSet
from cabin_crew_api.views import CabinAttendantViewSet
from passenger_api.views import PassengerViewSet

# 1. Ana router
router = DefaultRouter()

# 2. Ortak API'ler
router.register(r'vehicle-types', VehicleTypeViewSet)
router.register(r'airports', AirportViewSet)
router.register(r'languages', LanguageViewSet)
router.register(r'airlines', AirlineViewSet)

# 3. Flight API'leri
router.register(r'flights', FlightViewSet)
router.register(r'pilots', PilotViewSet)
router.register(r'rosters', RosterViewSet)
router.register(r'cabin-crew', CabinAttendantViewSet)
router.register(r'passengers', PassengerViewSet)

urlpatterns = [
    path("admin/", admin.site.urls),
    
    # --- AUTH ENDPOINTS ---
    
    # 1. Kayıt Ol (Sign Up)
    path('api/v1/auth/register/', RegisterView.as_view(), name='auth_register'),

    # 2. Ben Kimim? (Admin Kontrolü)
    path('api/v1/auth/me/', UserInfoView.as_view(), name='user_info'),

    # 3. Token Al (Login)
    path('api/token/', TokenObtainPairView.as_view(), name='token_obtain_pair'),
    
    # 4. Token Yenile
    path('api/token/refresh/', TokenRefreshView.as_view(), name='token_refresh'),

    # --- API ROUTER ---
    path('api/v1/', include(router.urls)),
]