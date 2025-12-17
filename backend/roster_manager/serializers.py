from rest_framework import serializers
from .models import Roster, RosterPilotAssignment, RosterCabinAssignment
from crew_api.serializers import PilotSerializer 
from cabin_crew_api.serializers import CabinAttendantSerializer
from flight_api.models import Flight
from crew_api.models import Pilot

class RosterPilotAssignmentSerializer(serializers.ModelSerializer):
    # 'pilot' alanını sadece ID olarak değil, tüm Pilot detaylarıyla göster
    pilot = PilotSerializer(read_only=True) 

    class Meta:
        model = RosterPilotAssignment
        fields = ['pilot']

class RosterCabinAssignmentSerializer(serializers.ModelSerializer):
    attendant = CabinAttendantSerializer(read_only=True)
    
    class Meta:
        model = RosterCabinAssignment
        fields = ['attendant']

class RosterSerializer(serializers.ModelSerializer):
    assigned_pilots = RosterPilotAssignmentSerializer(many=True, read_only=True)
    assigned_cabin = RosterCabinAssignmentSerializer(many=True, read_only=True)
    flight_number = serializers.CharField(write_only=True)

    class Meta:
        model = Roster
        fields = ['flight', 'created_at', 'assigned_pilots','assigned_cabin', 'flight_number']
        read_only_fields = ['flight', 'created_at', 'assigned_pilots', 'assigned_cabin']

# 1. TABULAR VIEW İÇİN 
# (Tip, İsim ve ID bilgisi)
class TabularViewSerializer(serializers.Serializer):
    person_type = serializers.CharField()
    person_id = serializers.CharField()
    name = serializers.CharField()

# 2. EXTENDED VIEW İÇİN 
# (Ayrı ayrı 3 tablo için)
class ExtendedViewSerializer(serializers.Serializer):
    flight_crew = PilotSerializer(many=True)
    # (Arkadaşının API'leri bitince bunlar eklenecek)
    # cabin_crew = CabinCrewSerializer(many=True) 
    # passengers = PassengerSerializer(many=True)
    
# 3. PLANE VIEW İÇİN 
class PlaneViewSeatSerializer(serializers.Serializer):
    seat_number = serializers.CharField()
    person_type = serializers.CharField()
    person_id = serializers.CharField()
    name = serializers.CharField()

class PlaneViewSerializer(serializers.Serializer):
    flight_number = serializers.CharField()
    vehicle_type_name = serializers.CharField()
    seat_plan_json = serializers.JSONField()
    seat_map = PlaneViewSeatSerializer(many=True)