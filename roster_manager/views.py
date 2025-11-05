from django.shortcuts import render
# roster_manager/views.py
from rest_framework import viewsets, status
from rest_framework.response import Response
from rest_framework.decorators import action
from .models import Roster, RosterPilotAssignment
from .serializers import RosterSerializer, TabularViewSerializer, ExtendedViewSerializer, PlaneViewSerializer
from flight_api.models import Flight
from crew_api.models import Pilot
from .services import assign_seats
# (Arkadaşının modelleri bitince onlar da import edilecek)

class RosterViewSet(viewsets.ModelViewSet):
    """
    Roster'ları listele ve yeni Roster oluştur.
    """
    queryset = Roster.objects.all()
    serializer_class = RosterSerializer

    def create(self, request, *args, **kwargs):
        """
        POST isteği ile yeni bir Roster'ı otomatik oluşturur.
        Body'de { "flight_number": "TK1923" } beklenir.
        """
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        flight_number = serializer.validated_data['flight_number']

        # --- İŞ MANTIĞI (Greedy Approach ) BAŞLANGIÇ ---
        
        try:
            flight = Flight.objects.get(flight_number=flight_number)
        except Flight.DoesNotExist:
            return Response({"error": "Uçuş bulunamadı"}, status=status.HTTP_404_NOT_FOUND)

        # 1. Uçuş gereksinimlerini al
        vehicle = flight.vehicle_type
        distance = flight.distance_km

        # 2. Pilotları Seç (Kısıtlamalara göre )
        # Gereken: 1 Kıdemli, 1 Kıdemsiz
        
        # Uygun kıdemli pilotu "greedy" (bulduğu ilk) olarak seç
        senior_pilot = Pilot.objects.filter(
            seniority_level='senior',
            vehicle_restriction=vehicle,
            allowed_range_km__gte=distance
        ).first() 

        # Uygun kıdemsiz pilotu "greedy" (bulduğu ilk) olarak seç
        junior_pilot = Pilot.objects.filter(
            seniority_level='junior',
            vehicle_restriction=vehicle,
            allowed_range_km__gte=distance
        ).first()

        if not senior_pilot or not junior_pilot:
            return Response(
                {"error": "Bu kısıtlamalara uygun yeterli pilot bulunamadı."}, 
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # --- (Arkadaşının API'leri için Kabin Ekibi seçimi buraya gelecek) ---
        # --- (Koltuk atama mantığı buraya gelecek) ---

        # 3. Roster'ı ve atamaları veritabanına kaydet
        roster, created = Roster.objects.get_or_create(flight=flight)
        
        # (Eğer daha önce oluşturulduysa, eski pilotları temizle)
        roster.assigned_pilots.all().delete() 
        
        RosterPilotAssignment.objects.create(roster=roster, pilot=senior_pilot)
        RosterPilotAssignment.objects.create(roster=roster, pilot=junior_pilot)

        # --- İŞ MANTIĞI BİTİŞ ---

        # Sonucu (oluşturulan Roster'ı) kullanıcıya geri döndür
        read_serializer = self.get_serializer(roster)
        return Response(read_serializer.data, status=status.HTTP_201_CREATED)
    
    def _get_roster_data(self, pk=None):
        """
        Bir Roster'ı ve ilişkili tüm verileri (Pilot, Kabin, Yolcu)
        çeken yardımcı bir fonksiyon.
        """
        try:
            roster = self.get_queryset().get(flight_id=pk)
        except Roster.DoesNotExist:
            return None, None, None, None # Hata durumu

        flight = roster.flight
        pilots = Pilot.objects.filter(rosterpilotassignment__roster=roster)
        
        # --- TAKLİT (MOCK) VERİ BAŞLANGIÇ ---
        # (Arkadaşının API'leri bitene kadar burayı sahte veriyle dolduruyoruz)
        
        # Sahte Kabin Ekibi verisi
        cabin_crew_mock = [
            {'id': 'C101', 'name': 'Kabin Amiri (Mock)', 'attendant_type': 'chief'},
            {'id': 'C102', 'name': 'Kabin Memuru (Mock)', 'attendant_type': 'regular'},
        ]
        
        # Sahte Yolcu verisi (Koltuk ataması yapılmış gibi)
        passengers_mock = [
            {'id': 'P101', 'name': 'Yolcu 1 (Mock)', 'assigned_seat': '1A'},
            {'id': 'P102', 'name': 'Yolcu 2 (Mock)', 'assigned_seat': '1B'},
        ]
        
        # --- TAKLİT (MOCK) VERİ BİTİŞ ---
        
        return roster, flight, pilots, cabin_crew_mock, passengers_mock


    # 1. TABULAR VIEW ENDPOINT'İ 
    @action(detail=True, methods=['get'], url_path='tabular-view')
    def tabular_view(self, request, pk=None):
        roster, flight, pilots, cabin_crew, passengers = self._get_roster_data(pk)
        if not roster:
            return Response({"error": "Roster not found"}, status=status.HTTP_404_NOT_FOUND)

        data = []
        # Pilotları ekle
        for person in pilots:
            data.append({"person_type": "Flight Crew", "person_id": person.pilot_id, "name": person.name})
        # (Mock) Kabin ekibini ekle
        for person in cabin_crew:
            data.append({"person_type": "Cabin Crew", "person_id": person['id'], "name": person['name']})
        # (Mock) Yolcuları ekle
        for person in passengers:
            data.append({"person_type": "Passenger", "person_id": person['id'], "name": person['name']})

        serializer = TabularViewSerializer(data, many=True)
        return Response(serializer.data)


    # 2. EXTENDED VIEW ENDPOINT'İ 
    @action(detail=True, methods=['get'], url_path='extended-view')
    def extended_view(self, request, pk=None):
        roster, flight, pilots, cabin_crew, passengers = self._get_roster_data(pk)
        if not roster:
            return Response({"error": "Roster not found"}, status=status.HTTP_404_NOT_FOUND)

        data = {
            "flight_crew": pilots,
            # "cabin_crew": cabin_crew, # (Gerçek veri gelince açılacak)
            # "passengers": passengers, # (Gerçek veri gelince açılacak)
        }
        
        # Serializer, 'flight_crew' listesini alacak
        serializer = ExtendedViewSerializer(data) 
        return Response(serializer.data)


    # 3. PLANE VIEW ENDPOINT'İ 
    @action(detail=True, methods=['get'], url_path='plane-view')
    def plane_view(self, request, pk=None):
        roster, flight, pilots, cabin_crew, passengers = self._get_roster_data(pk)
        if not roster:
            return Response({"error": "Roster not found"}, status=status.HTTP_404_NOT_FOUND)

        seat_map_data = []
        # (Mock) Koltuk haritasını doldur
        for person in passengers:
             seat_map_data.append({
                 "seat_number": person['seat_number'],
                 "person_type": "Passenger",
                 "person_id": person['id'],
                 "name": person['name']
             })
        
        data = {
            "flight_number": flight.flight_number,
            "vehicle_type_name": flight.vehicle_type.type_name,
            "seat_plan_json": flight.vehicle_type.seat_plan_json, # Koltuk planı
            "seat_map": seat_map_data
        }
        
        serializer = PlaneViewSerializer(data)
        return Response(serializer.data)
    
    def _get_roster_data(self, pk=None):
        """
        Bir Roster'ı ve ilişkili tüm verileri (Pilot, Kabin, Yolcu)
        çeken yardımcı bir fonksiyon.
        """
        try:
            # 1. Ana Roster nesnesini veritabanından çek
            roster = self.get_queryset().get(flight_id=pk) # type: ignore
        except Roster.DoesNotExist:
            # Eğer Roster bulunamazsa, None döndürerek hatayı önle
            return None, None, None, None, None 

        # 2. Gerekli değişkenleri tanımla (HATANIN ÇÖZÜLDÜĞÜ YER)
        # 'roster' bulunduktan sonra 'flight' ve 'pilots' değişkenlerini tanımlıyoruz
        
        flight = roster.flight # type: ignore
        
        pilots = Pilot.objects.filter(rosterpilotassignment__roster=roster) # type: ignore
        
        # --- TAKLİT (MOCK) VERİ BAŞLANGIÇ ---
        
        # Sahte Kabin Ekibi verisi
        cabin_crew_mock = [
            {'id': 'C101', 'name': 'Kabin Amiri (Mock)', 'attendant_type': 'chief'},
            {'id': 'C102', 'name': 'Kabin Memuru (Mock)', 'attendant_type': 'regular'},
        ]
        
        # Sahte Yolcu verisi (Koltukları 'None' olarak)
        passengers_mock_data = [
            {'id': 'P101', 'name': 'Yolcu 1 (İlişkili)', 'seat_number': None, 'affiliated_ids': ['P102'], 'seat_type': 'business'},
            {'id': 'P102', 'name': 'Yolcu 2 (İlişkili)', 'seat_number': None, 'affiliated_ids': ['P101'], 'seat_type': 'business'},
            {'id': 'P103', 'name': 'Yolcu 3 (Tekil)', 'seat_number': None, 'affiliated_ids': [], 'seat_type': 'economy'},
        ]
        
        # --- TAKLİT (MOCK) VERİ BİTİŞ ---

        # 3. YENİ KOLTUK ATAMA MANTIĞINI ÇAĞIR
        seat_plan = flight.vehicle_type.seat_plan_json # type: ignore
        passengers_with_seats = assign_seats(seat_plan, passengers_mock_data)

        # 4. Fonksiyonun geri kalanını 'passengers_with_seats' ile güncelle
        return roster, flight, pilots, cabin_crew_mock, passengers_with_seats # type: ignore
