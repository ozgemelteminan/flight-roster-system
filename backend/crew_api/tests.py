from django.test import TestCase
from django.core.exceptions import ValidationError
from crew_api.models import Pilot
from common_api.models import VehicleType

class CrewApiTests(TestCase):
    def setUp(self):
        self.vehicle = VehicleType.objects.create(type_name="Cessna", max_passengers=4, seat_plan_json={}, standard_menu_json={})

    def test_create_valid_pilot(self):
        
        pilot = Pilot.objects.create(
            pilot_id="P001",
            name="Vecihi Hurkus",
            age=40,
            nationality="TR",
            allowed_range_km=2000,
            seniority_level="Senior",
            vehicle_restriction=self.vehicle
        )
        self.assertEqual(pilot.name, "Vecihi Hurkus")

    def test_negative_age_validation(self):
        
        pilot = Pilot(
            pilot_id="P_ERR",
            name="Benjamin Button",
            age=-5, # HATA!
            nationality="US",
            allowed_range_km=1000,
            seniority_level="Junior",
            vehicle_restriction=self.vehicle
        )
        with self.assertRaises(ValidationError):
            pilot.full_clean()

    def test_negative_range_validation(self):
        
        pilot = Pilot(
            pilot_id="P_RANGE",
            name="Test Pilot",
            age=30,
            nationality="UK",
            allowed_range_km=-100, # HATA!
            seniority_level="Junior",
            vehicle_restriction=self.vehicle
        )
        with self.assertRaises(ValidationError):
            pilot.full_clean()

    def test_pilot_vehicle_relation(self):
       
        pilot = Pilot.objects.create(
            pilot_id="P002",
            name="Sabiha Gokcen",
            age=35,
            nationality="TR",
            allowed_range_km=5000,
            seniority_level="Senior",
            vehicle_restriction=self.vehicle
        )
        self.assertEqual(pilot.vehicle_restriction.type_name, "Cessna")