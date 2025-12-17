from django.test import TestCase
from django.core.exceptions import ValidationError
from passenger_api.models import Passenger
from flight_api.models import Flight
from common_api.models import Airport, VehicleType
from django.utils import timezone
from datetime import timedelta

class PassengerApiTests(TestCase):
    def setUp(self):
        source = Airport.objects.create(code="JFK", name="New York", city="NY", country="USA")
        dest = Airport.objects.create(code="CDG", name="Paris", city="Paris", country="FR")
        vehicle = VehicleType.objects.create(type_name="B777", max_passengers=300, seat_plan_json={}, standard_menu_json={})
        
        self.flight = Flight.objects.create(
            flight_number="TK999",
            source_airport=source,
            destination_airport=dest,
            vehicle_type=vehicle,
            departure_time=timezone.now() + timedelta(days=1),
            duration_minutes=400,
            distance_km=6000
        )

    def test_create_valid_passenger(self):
        pax = Passenger.objects.create(
            passenger_id="PAX1",
            name="James Bond",
            age=40,
            nationality="UK",
            seat_type="business",
            flight=self.flight
        )
        self.assertEqual(pax.nationality, "UK")

    def test_negative_age_passenger(self):
        pax = Passenger(
            passenger_id="PAX_ERR",
            name="Baby Error",
            age=-1, 
            nationality="US",
            seat_type="economy",
            flight=self.flight
        )
        with self.assertRaises(ValidationError):
            pax.full_clean()

    def test_parent_child_relationship(self):
        
        dad = Passenger.objects.create(
            passenger_id="DAD1", name="Dad", age=40, nationality="TR", seat_type="economy", flight=self.flight
        )
        child = Passenger.objects.create(
            passenger_id="KID1", name="Kid", age=5, nationality="TR", seat_type="economy", 
            flight=self.flight,
            parent=dad 
        )
        self.assertEqual(child.parent.name, "Dad")

    def test_passenger_without_flight(self):
        with self.assertRaises(Exception): 
            Passenger.objects.create(
                passenger_id="GHOST",
                name="No Flight Man",
                age=30,
                nationality="TR",
                seat_type="economy",
                flight=None 
            )