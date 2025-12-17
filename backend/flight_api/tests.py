from django.test import TestCase
from django.utils import timezone
from django.core.exceptions import ValidationError
from django.db.utils import IntegrityError
from datetime import timedelta
from flight_api.models import Flight
from common_api.models import Airport, VehicleType

class FlightApiTests(TestCase):
    def setUp(self):
        # Test ortamını hazırla
        self.source = Airport.objects.create(code="ESB", name="Ankara", city="Ankara", country="TR")
        self.dest = Airport.objects.create(code="LHR", name="London", city="London", country="UK")
        self.vehicle = VehicleType.objects.create(type_name="B737", max_passengers=180, seat_plan_json={}, standard_menu_json={})

    def test_create_valid_flight(self):
        flight = Flight.objects.create(
            flight_number="TK101",
            source_airport=self.source,
            destination_airport=self.dest,
            vehicle_type=self.vehicle,
            departure_time=timezone.now() + timedelta(days=1),
            duration_minutes=120,
            distance_km=2500
        )
        self.assertEqual(flight.flight_number, "TK101")

    def test_negative_duration_check(self):
        flight = Flight(
            flight_number="TK_ERR",
            source_airport=self.source,
            destination_airport=self.dest,
            vehicle_type=self.vehicle,
            departure_time=timezone.now(),
            duration_minutes=-10, # HATA!
            distance_km=100
        )
        with self.assertRaises(ValidationError):
            flight.full_clean()

    def test_negative_distance_check(self):
        flight = Flight(
            flight_number="TK_DIST",
            source_airport=self.source,
            destination_airport=self.dest,
            vehicle_type=self.vehicle,
            departure_time=timezone.now(),
            duration_minutes=100,
            distance_km=-500 # HATA!
        )
        with self.assertRaises(ValidationError):
            flight.full_clean()

    def test_duplicate_flight_number(self):
        Flight.objects.create(
            flight_number="TK_UNIQ",
            source_airport=self.source,
            destination_airport=self.dest,
            vehicle_type=self.vehicle,
            departure_time=timezone.now(),
            duration_minutes=100,
            distance_km=100
        )
        
        with self.assertRaises(IntegrityError): 
            Flight.objects.create(
                flight_number="TK_UNIQ",
                source_airport=self.source,
                destination_airport=self.dest,
                vehicle_type=self.vehicle,
                departure_time=timezone.now(),
                duration_minutes=120,
                distance_km=200
            )