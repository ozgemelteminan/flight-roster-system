from django.db import transaction # <-- BU SATIRI EKLEMEYİ UNUTMAYIN
from django.shortcuts import render
from django.shortcuts import get_object_or_404
from rest_framework import viewsets, status
from rest_framework.response import Response
from rest_framework.decorators import action

# Modeller
from .models import Roster, RosterPilotAssignment, RosterCabinAssignment, RosterPassenger
from flight_api.models import Flight
from crew_api.models import Pilot
from cabin_crew_api.models import CabinAttendant
from passenger_api.models import Passenger

# Serializerlar
from .serializers import (
    RosterSerializer, 
    TabularViewSerializer, 
    ExtendedViewSerializer, 
    PlaneViewSerializer
)
# Pilot ve Kabin Serializerlarını manuel import ediyoruz (Extended View için)
from crew_api.serializers import PilotSerializer
from cabin_crew_api.serializers import CabinAttendantSerializer

# Servisler
from .services import assign_seats

class RosterViewSet(viewsets.ModelViewSet):
    """
    Roster'ları yöneten ana ViewSet.
    Create, List ve özel görünümler (Tabular, Extended, Plane) burada bulunur.
    """
    queryset = Roster.objects.all()
    serializer_class = RosterSerializer

    # --- 1. ROSTER OLUŞTURMA (GREEDY) ---
    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        flight_number = serializer.validated_data['flight_number']

        try:
            flight = Flight.objects.get(flight_number=flight_number)
        except Flight.DoesNotExist:
            return Response({"error": "Uçuş bulunamadı"}, status=status.HTTP_404_NOT_FOUND)

        vehicle = flight.vehicle_type
        distance = flight.distance_km

        # --- A. PİLOT SEÇİMİ ---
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

        selected_pilots = []
        if available_seniors.exists():
            selected_pilots.append(available_seniors.first()) 
        if available_juniors.exists():
            selected_pilots.append(available_juniors.first()) 
        
        trainees_to_add = available_trainees[:2] 
        selected_pilots.extend(list(trainees_to_add))

        if not (available_seniors.exists() and available_juniors.exists()):
            return Response(
                {"error": "Yeterli pilot (1 Senior, 1 Junior) bulunamadı."}, 
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # --- B. KABİN EKİBİ SEÇİMİ ---
        available_chiefs = CabinAttendant.objects.filter(
            attendant_type='chief', vehicle_restrictions=vehicle
        )
        available_regulars = CabinAttendant.objects.filter(
            attendant_type='regular', vehicle_restrictions=vehicle
        )
        available_chefs = CabinAttendant.objects.filter(
            attendant_type='chef', vehicle_restrictions=vehicle
        )

        selected_chiefs = available_chiefs[:4]    
        selected_regulars = available_regulars[:16] 
        selected_chefs = available_chefs[:2]       

        if len(selected_chiefs) < 1 or len(selected_regulars) < 4:
            return Response(
                {"error": f"Yeterli kabin ekibi bulunamadı. (1 Chief, 4 Regular gerekli). Mevcut: {len(selected_chiefs)} Chief, {len(selected_regulars)} Regular"}, 
                status=status.HTTP_400_BAD_REQUEST
            )

        all_selected_crew = list(selected_chiefs) + list(selected_regulars) + list(selected_chefs)

        # --- C. ŞEF MENÜ ---
        menu_additions = []
        if selected_chefs:
            for chef in selected_chefs:
                recipes = chef.recipes.all()
                if recipes.exists():
                    random_recipe = recipes.order_by('?').first()
                    menu_additions.append(random_recipe.recipe_name)

        # --- D. KAYIT ---
        roster, created = Roster.objects.get_or_create(flight=flight)
        
        roster.assigned_pilots.all().delete() 
        roster.assigned_cabin.all().delete()
        
        for pilot in selected_pilots:
            RosterPilotAssignment.objects.create(roster=roster, pilot=pilot)
        
        for attendant in all_selected_crew:
            RosterCabinAssignment.objects.create(roster=roster, attendant=attendant)
            
        if menu_additions:
            roster.roster_json_export = {"menu_additions": menu_additions}
            roster.save()

        read_serializer = self.get_serializer(roster)
        return Response(read_serializer.data, status=status.HTTP_201_CREATED)

    # --- YENİ EKLENEN: PERSONEL DEĞİŞTİRME ---
    @action(detail=False, methods=['post'], url_path='replace-crew')
    def replace_crew(self, request):
        """
        Mevcut bir personeli (Pilot/Kabin) listeden çıkarıp yenisini ekler.
        Transaction (Atomik işlem) ve Duplicate kontrolü içerir.
        """
        flight_number = request.data.get('flight_number')
        old_id = request.data.get('old_id')
        new_id = request.data.get('new_id')
        role = request.data.get('role')

        try:
            # Tüm işlemi bir transaction içine alıyoruz.
            # Eğer hata çıkarsa veritabanı eski haline döner (Rollback).
            with transaction.atomic():
                
                try:
                    roster = Roster.objects.get(flight__flight_number=flight_number)
                except Roster.DoesNotExist:
                    return Response({"error": "Roster bulunamadı"}, status=404)

                if role == 'pilot':
                    # 1. KONTROL: Yeni seçilen kişi zaten listede mi?
                    if RosterPilotAssignment.objects.filter(roster=roster, pilot__pilot_id=new_id).exists():
                        return Response({"error": "Seçilen pilot zaten bu uçuşta görevli!"}, status=400)

                    # 2. ESKİYİ BUL VE SİL
                    old_assignment = RosterPilotAssignment.objects.filter(roster=roster, pilot__pilot_id=old_id).first()
                    if not old_assignment:
                        return Response({"error": f"Silinecek pilot ({old_id}) listede bulunamadı. Belki daha önce silinmiştir."}, status=400)
                    
                    old_assignment.delete()
                    
                    # 3. YENİYİ EKLE
                    # Eğer pilot ID yanlışsa get_object_or_404 hata fırlatır ve transaction geri alınır.
                    new_pilot = get_object_or_404(Pilot, pilot_id=new_id)
                    RosterPilotAssignment.objects.create(roster=roster, pilot=new_pilot)
                    
                elif role == 'cabin':
                    # 1. KONTROL: Yeni seçilen kişi zaten listede mi?
                    if RosterCabinAssignment.objects.filter(roster=roster, attendant__attendant_id=new_id).exists():
                        return Response({"error": "Seçilen kabin memuru zaten bu uçuşta görevli!"}, status=400)

                    # 2. ESKİYİ BUL VE SİL
                    old_assignment = RosterCabinAssignment.objects.filter(roster=roster, attendant__attendant_id=old_id).first()
                    if not old_assignment:
                        return Response({"error": f"Silinecek memur ({old_id}) listede bulunamadı."}, status=400)

                    old_assignment.delete()

                    # 3. YENİYİ EKLE
                    new_attendant = get_object_or_404(CabinAttendant, attendant_id=new_id)
                    RosterCabinAssignment.objects.create(roster=roster, attendant=new_attendant)

                else:
                    return Response({"error": "Geçersiz rol"}, status=400)

                return Response({"status": "success", "message": "Personel başarıyla değiştirildi."})

        except Exception as e:
            # Beklenmedik bir hata olursa (500'ü yakala ve 400 dön)
            return Response({"error": f"İşlem başarısız: {str(e)}"}, status=400)
        
    # --- YARDIMCI FONKSİYON: VERİ ÇEKME ---
    def _get_roster_data(self, pk=None):
        try:
            # pk burada flight_number (string) olarak geliyor (örn: TK1923)
            # Bu yüzden flight__flight_number ile arıyoruz
            roster = self.get_queryset().get(flight__flight_number=pk)
        except Roster.DoesNotExist:
            return None, None, None, None, None

        flight = roster.flight
        # İlişkili tablolardan verileri çekiyoruz
        pilots = Pilot.objects.filter(rosterpilotassignment__roster=roster)
        cabin_crew = CabinAttendant.objects.filter(rostercabinassignment__roster=roster)
        passengers_from_db = Passenger.objects.filter(flight=flight)

        passengers_data = []
        for p in passengers_from_db:
            passengers_data.append({
                'id': p.passenger_id,
                'name': p.name,
                'seat_number': p.seat_number,
                'seat_type': p.seat_type,
                # affiliated_passengers ManyToMany olduğu için all() kullanıyoruz
                'affiliated_ids': list(p.affiliated_passengers.all().values_list('passenger_id', flat=True)) 
            })

        # Koltuk atama servisi
        seat_plan = flight.vehicle_type.seat_plan_json
        passengers_with_seats = assign_seats(seat_plan, passengers_data)
        
        # Atanan koltukları DB'ye geri yaz (Opsiyonel ama iyi olur)
        for p_data in passengers_with_seats:
            if p_data.get('seat_number'):
                Passenger.objects.filter(passenger_id=p_data['id']).update(seat_number=p_data['seat_number'])
        
        return roster, flight, pilots, cabin_crew, passengers_with_seats

    # --- 2. TABULAR VIEW ---
    @action(detail=True, methods=['get'], url_path='tabular-view')
    def tabular_view(self, request, pk=None):
        roster, flight, pilots, cabin_crew, passengers = self._get_roster_data(pk)
        if not roster:
            return Response({"error": "Roster not found"}, status=status.HTTP_404_NOT_FOUND)

        data = []
        for person in pilots:
            data.append({"person_type": "Flight Crew", "person_id": person.pilot_id, "name": person.name})
        for person in cabin_crew:
            data.append({"person_type": "Cabin Crew", "person_id": person.attendant_id, "name": person.name})
        for person in passengers:
            data.append({"person_type": "Passenger", "person_id": person['id'], "name": person['name']})

        serializer = TabularViewSerializer(data, many=True)
        return Response(serializer.data)

    # --- 3. EXTENDED VIEW ---
    @action(detail=True, methods=['get'], url_path='extended-view')
    def extended_view(self, request, pk=None):
        roster, flight, pilots, cabin_crew, passengers = self._get_roster_data(pk)
        if not roster:
            return Response({"error": "Roster not found"}, status=status.HTTP_404_NOT_FOUND)

        passengers_serialized = []
        for p_data in passengers:
            passengers_serialized.append({
                'passenger_id': p_data['id'],
                'name': p_data['name'],
                'seat_number': p_data['seat_number'],
                'seat_type': p_data.get('seat_type', 'economy'),
                'age': 30 # DB'den yaş çekilebilir
            })

        data = {
            "flight_number": flight.flight_number, # Frontend için eklendi
            "flight_crew": PilotSerializer(pilots, many=True).data,
            "cabin_crew": CabinAttendantSerializer(cabin_crew, many=True).data,
            "passengers": passengers_serialized,
        }
        
        return Response(data)

    # --- 4. PLANE VIEW ---
    @action(detail=True, methods=['get'], url_path='plane-view')
    def plane_view(self, request, pk=None):
        roster, flight, pilots, cabin_crew, passengers = self._get_roster_data(pk)
        if not roster:
            return Response({"error": "Roster not found"}, status=status.HTTP_404_NOT_FOUND)

        seat_map_data = []
        for person in passengers:
             seat_map_data.append({
                 "seat_number": person['seat_number'],
                 "person_type": "Passenger",
                 "person_id": person['id'],
                 "name": person['name'],
                 "seat_type": person.get('seat_type')
             })
        
        data = {
            "flight_number": flight.flight_number,
            "vehicle_type_name": flight.vehicle_type.type_name,
            "seat_plan_json": flight.vehicle_type.seat_plan_json,
            "seat_map": seat_map_data
        }
        
        serializer = PlaneViewSerializer(data)
        return Response(serializer.data)