from django.test import TestCase
from django.db.utils import IntegrityError
from django.core.exceptions import ValidationError
from common_api.models import Airport, VehicleType

class CommonApiTests(TestCase):
    def setUp(self):
       
        self.airport = Airport.objects.create(
            code="IST", name="Istanbul Airport", city="Istanbul", country="Turkey"
        )

    def test_create_valid_airport(self):
       
        ist = Airport.objects.get(code="IST")
        self.assertEqual(ist.city, "Istanbul")

    def test_duplicate_airport_code(self):
        with self.assertRaises(IntegrityError):
            Airport.objects.create(
                code="IST", 
                name="Duplicate Istanbul",
                city="Istanbul",
                country="Turkey"
            )

    def test_negative_passenger_capacity(self):
        
        vehicle = VehicleType(
            type_name="Impossible Plane",
            max_passengers=-50, 
            seat_plan_json={},
            standard_menu_json={}
        )
        with self.assertRaises(ValidationError):
            vehicle.full_clean()

    def test_vehicle_json_storage(self):
        
        plan = {"business": 10, "economy": 150}
        vehicle = VehicleType.objects.create(
            type_name="Airbus A320",
            max_passengers=160,
            seat_plan_json=plan,
            standard_menu_json={}
        )
        self.assertEqual(vehicle.seat_plan_json['business'], 10)