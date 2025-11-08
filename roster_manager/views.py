from django.shortcuts import render
# roster_manager/views.py
from rest_framework import viewsets, status
from rest_framework.response import Response
from rest_framework.decorators import action
from .models import Roster, RosterPilotAssignment, RosterCabinAssignment, RosterPassenger
from .serializers import RosterSerializer, TabularViewSerializer, ExtendedViewSerializer, PlaneViewSerializer
from flight_api.models import Flight
from crew_api.models import Pilot
from cabin_crew_api.models import CabinAttendant
from passenger_api.models import Passenger
from .services import assign_seats
# (Arkadaşının modelleri bitince onlar da import edilecek)

class RosterViewSet(viewsets.ModelViewSet):
    """
    Roster'ları listele ve yeni Roster oluştur.
    """
    queryset = Roster.objects.all()
    serializer_class = RosterSerializer

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        flight_number = serializer.validated_data['flight_number']

        # --- İŞ MANTIĞI (Greedy Approach) BAŞLANGIÇ ---
        
        try:
            flight = Flight.objects.get(flight_number=flight_number)
        except Flight.DoesNotExist:
            return Response({"error": "Uçuş bulunamadı"}, status=status.HTTP_404_NOT_FOUND)

        vehicle = flight.vehicle_type
        distance = flight.distance_km

        # --- 1. PİLOT SEÇİMİ (GELİŞMİŞ) ---
        # Gerekli Pilotları bul (Kural: 1 Senior, 1 Junior, 0-2 Trainee) 
        
        # Uygun olan tüm pilotları bul
        available_seniors = Pilot.objects.filter(
            seniority_level='senior',
            vehicle_restriction=vehicle,
            allowed_range_km__gte=distance
        )
        available_juniors = Pilot.objects.filter(
            seniority_level='junior',
            vehicle_restriction=vehicle,
            allowed_range_km__gte=distance
        )
        available_trainees = Pilot.objects.filter(
            seniority_level='trainee',
            vehicle_restriction=vehicle,
            allowed_range_km__gte=distance
        )

        # "Greedy" (Açgözlü) seçim yap
        selected_pilots = []
        if available_seniors.exists():
            selected_pilots.append(available_seniors.first()) # 1 Senior al
        if available_juniors.exists():
            selected_pilots.append(available_juniors.first()) # 1 Junior al
        
        # En fazla 2 Trainee al
        trainees_to_add = available_trainees[:2] 
        selected_pilots.extend(list(trainees_to_add))

        # Ana kuralı kontrol et (En az 1 Senior ve 1 Junior olmalı)
        if not (available_seniors.exists() and available_juniors.exists()):
            return Response(
                {"error": "Bu kısıtlamalara uygun (en az 1 Senior ve 1 Junior) pilot bulunamadı."}, 
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # --- 2. KABİN EKİBİ SEÇİMİ (GELİŞMİŞ) ---
        # Kural: 1-4 Chief, 4-16 Regular, 0-2 Chef 
        
        available_chiefs = CabinAttendant.objects.filter(
            attendant_type='chief', vehicle_restrictions=vehicle
        )
        available_regulars = CabinAttendant.objects.filter(
            attendant_type='regular', vehicle_restrictions=vehicle
        )
        available_chefs = CabinAttendant.objects.filter(
            attendant_type='chef', vehicle_restrictions=vehicle
        )

        # "Greedy" (Açgözlü) seçim yap
        selected_chiefs = available_chiefs[:4]     # 4'e kadar al (ama en az 1 lazım)
        selected_regulars = available_regulars[:16] # 16'ya kadar al (ama en az 4 lazım)
        selected_chefs = available_chefs[:2]       # 2'ye kadar al (0 da olabilir)

        # Ana kuralı kontrol et
        if len(selected_chiefs) < 1 or len(selected_regulars) < 4:
            return Response(
                {"error": f"Bu kısıtlamalara uygun yeterli kabin ekibi bulunamadı (En az 1 Chief ve 4 Regular lazım). Bulunan: {len(selected_chiefs)} Chief, {len(selected_regulars)} Regular"}, 
                status=status.HTTP_400_BAD_REQUEST
            )

        all_selected_crew = list(selected_chiefs) + list(selected_regulars) + list(selected_chefs)

        # --- 3. ŞEF MENÜ MANTIĞI --- 
        menu_additions = []
        if selected_chefs:
            for chef in selected_chefs:
                # Şefin tariflerini al
                recipes = chef.recipes.all()
                if recipes.exists():
                    # Rastgele bir tarif seç (eğer varsa)
                    random_recipe = recipes.order_by('?').first()
                    menu_additions.append(random_recipe.recipe_name)
        
        print(f"Uçuşa eklenecek ekstra tarifler: {menu_additions}")

        # --- 4. VERİTABANINA KAYDETME ---
        roster, created = Roster.objects.get_or_create(flight=flight)
        
        # Eski kayıtları temizle
        roster.assigned_pilots.all().delete() 
        roster.assigned_cabin.all().delete()
        
        # Yeni pilotları kaydet
        for pilot in selected_pilots:
            RosterPilotAssignment.objects.create(roster=roster, pilot=pilot)
        
        # Yeni kabin ekibini kaydet
        for attendant in all_selected_crew:
            RosterCabinAssignment.objects.create(roster=roster, attendant=attendant)
            
        # (Opsiyonel) Roster'ın JSON'una menü eklemelerini kaydet
        if menu_additions:
            roster.roster_json_export = {"menu_additions": menu_additions}
            roster.save()

        # --- İŞ MANTIĞI BİTİŞ ---

        read_serializer = self.get_serializer(roster)
        return Response(read_serializer.data, status=status.HTTP_201_CREATED)
    
    def _get_roster_data(self, pk=None):
        """
        Bir Roster'ı ve ilişkili tüm verileri (Pilot, Kabin, Yolcu)
        çeken yardımcı bir fonksiyon.
        """
        try:
            roster = self.get_queryset().get(flight_id=pk) # type: ignore
        except Roster.DoesNotExist:
            return None, None, None, None, None

        flight = roster.flight # type: ignore
        pilots = Pilot.objects.filter(rosterpilotassignment__roster=roster) # type: ignore
        cabin_crew = CabinAttendant.objects.filter(rostercabinassignment__roster=roster) # type: ignore
        passengers_from_db = Passenger.objects.filter(flight=flight)

        # Yolcuları, koltuk atama servisimizin anlayacağı
        # JSON (sözlük) formatına dönüştür
        passengers_data = []
        for p in passengers_from_db:
            passengers_data.append({
                'id': p.passenger_id,
                'name': p.name,
                'seat_number': p.seat_number, # Veritabanında koltuğu varsa onu kullanır
                # İlişkili yolcuları ID listesi olarak al
                'affiliated_ids': list(p.affiliated_passengers.values_list('passenger_id', flat=True)),
                'seat_type': p.seat_type
            })

        # 4. KOLTUK ATAMA SERVİSİNİ GERÇEK VERİYLE ÇAĞIR
        seat_plan = flight.vehicle_type.seat_plan_json # type: ignore
        passengers_with_seats = assign_seats(seat_plan, passengers_data)
        
        # 5. (İsteğe Bağlı) Atanan koltukları RosterPassenger modeline kaydet
        # Bu, Roster'ı her görüntülediğimizde koltukların değişmemesini sağlar
        for p_data in passengers_with_seats:
            passenger_obj = passengers_from_db.get(passenger_id=p_data['id'])
            RosterPassenger.objects.update_or_create(
                roster=roster, 
                passenger=passenger_obj,
                defaults={'assigned_seat': p_data['seat_number']}
            )
        
        return roster, flight, pilots, cabin_crew, passengers_with_seats # type: ignore

    @action(detail=True, methods=['get'], url_path='tabular-view')
    def tabular_view(self, request, pk=None):
        roster, flight, pilots, cabin_crew, passengers = self._get_roster_data(pk)
        if not roster:
            return Response({"error": "Roster not found"}, status=status.HTTP_404_NOT_FOUND)

        data = []
        # Gerçek Pilotları ekle
        for person in pilots:
            data.append({"person_type": "Flight Crew", "person_id": person.pilot_id, "name": person.name})
        # Gerçek Kabin ekibini ekle
        for person in cabin_crew:
            data.append({"person_type": "Cabin Crew", "person_id": person.attendant_id, "name": person.name})
        # Gerçek Yolcuları ekle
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

        # Yolcu verisi JSON (sözlük) olduğu için onu PassengerSerializer'dan geçiremeyiz.
        # Bu yüzden manuel olarak serialize ediyoruz.
        passengers_serialized = []
        for p_data in passengers:
            passengers_serialized.append({
                'passenger_id': p_data['id'],
                'name': p_data['name'],
                'seat_number': p_data['seat_number']
                # (İhtiyaca göre daha fazla alan eklenebilir)
            })

        data = {
            "flight_crew": pilots,
            "cabin_crew": cabin_crew,
            "passengers": passengers_serialized, # 'passengers' yerine bu serialize edilmiş listeyi kullan
        }
        
        # ExtendedViewSerializer'ı da güncellememiz gerekecek
        # Şimdilik bu şekilde veriyi döndürelim
        # serializer = ExtendedViewSerializer(data) 
        # return Response(serializer.data)
        
        # Geçici Çözüm (ExtendedViewSerializer güncellemesi gerekene kadar):
        from .serializers import PilotSerializer, CabinAttendantSerializer
        data["flight_crew"] = PilotSerializer(pilots, many=True).data
        data["cabin_crew"] = CabinAttendantSerializer(cabin_crew, many=True).data
        return Response(data)


    # 3. PLANE VIEW ENDPOINT'İ 
    @action(detail=True, methods=['get'], url_path='plane-view')
    def plane_view(self, request, pk=None):
        roster, flight, pilots, cabin_crew, passengers = self._get_roster_data(pk)
        if not roster:
            return Response({"error": "Roster not found"}, status=status.HTTP_404_NOT_FOUND)

        seat_map_data = []
        # Gerçek Koltuk haritasını doldur
        for person in passengers:
             seat_map_data.append({
                 "seat_number": person['seat_number'], # Artık 'seat_number' kullanıyoruz
                 "person_type": "Passenger",
                 "person_id": person['id'],
                 "name": person['name']
             })
        
        data = {
            "flight_number": flight.flight_number, # type: ignore
            "vehicle_type_name": flight.vehicle_type.type_name, # type: ignore
            "seat_plan_json": flight.vehicle_type.seat_plan_json, # type: ignore
            "seat_map": seat_map_data
        }
        
        serializer = PlaneViewSerializer(data)
        return Response(serializer.data)
