from django.test import TestCase
from django.core.exceptions import ValidationError
from django.utils import timezone
from datetime import timedelta
from common_api.models import Airport, VehicleType, Language
from flight_api.models import Flight
from crew_api.models import Pilot
from passenger_api.models import Passenger
from cabin_crew_api.models import CabinAttendant

class SystemIntegrationTests(TestCase):
    
    def setUp(self):
        
      
        self.ist = Airport.objects.create(code="IST", name="Istanbul Airport", city="Istanbul", country="TR")
        self.lhr = Airport.objects.create(code="LHR", name="London Heathrow", city="London", country="UK")
        self.vehicle = VehicleType.objects.create(
            type_name="Boeing 737", 
            max_passengers=150, 
            seat_plan_json={"rows": 30}, 
            standard_menu_json={}
        )

    def test_full_flight_creation_flow(self):
        
        # Flight API
        flight = Flight.objects.create(
            flight_number="TK1923",
            source_airport=self.ist,
            destination_airport=self.lhr,
            vehicle_type=self.vehicle,
            departure_time=timezone.now() + timedelta(hours=5),
            duration_minutes=240,
            distance_km=2500
        )

        # Passenger API -> Flight API
        passenger = Passenger.objects.create(
            passenger_id="PAX001",
            name="Integration Tester",
            age=25,
            nationality="TR",
            seat_type="economy",
            flight=flight 
        )

      
        # Passenger -> Flight -> Airport 
        self.assertEqual(passenger.flight.source_airport.code, "IST")
        print("\n✅ Integration 1: Passenger -> Flight -> Airport connection successful.")

    def test_crew_vehicle_compatibility(self):
        
        
       
        pilot = Pilot.objects.create(
            pilot_id="PLT99",
            name="Senior Pilot",
            age=45,
            nationality="US",
            allowed_range_km=5000,
            seniority_level="Senior",
            vehicle_restriction=self.vehicle 
        )

        
        flight = Flight.objects.create(
            flight_number="TK_TEST",
            source_airport=self.ist,
            destination_airport=self.lhr,
            vehicle_type=self.vehicle, 
            departure_time=timezone.now(),
            duration_minutes=100,
            distance_km=1000
        )

        
        self.assertEqual(pilot.vehicle_restriction, flight.vehicle_type)
        print("✅ Integration 2: Pilot and flight vehicle compatibility verified.")

    def test_cabin_crew_language_skill(self):
        
      
        english = Language.objects.create(name="English", code="EN")
        
       
        attendant = CabinAttendant.objects.create(
            attendant_id="CC_INT",
            name="Sarah Connor",
            age=30,
            nationality="UK",
            attendant_type="Chief"
        )
        
        # Many-to-Many 
        attendant.languages.add(english)
        
      
        saved_attendant = CabinAttendant.objects.get(attendant_id="CC_INT")
        self.assertTrue(saved_attendant.languages.filter(code="EN").exists())
        print("✅Integration 3: Cabin Crew and Language Relationship Verified.")