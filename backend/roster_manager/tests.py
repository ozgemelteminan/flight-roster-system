from django.test import TestCase
from django.utils import timezone
from django.db.utils import IntegrityError
from datetime import timedelta
from roster_manager.models import Roster, RosterPilotAssignment, RosterCabinAssignment
from flight_api.models import Flight
from crew_api.models import Pilot
from cabin_crew_api.models import CabinAttendant
from common_api.models import Airport, VehicleType

class RosterManagerTests(TestCase):
    def setUp(self):
        self.ist = Airport.objects.create(code="IST", name="Istanbul", city="IST", country="TR")
        self.lhr = Airport.objects.create(code="LHR", name="London", city="LON", country="UK")
        self.vehicle = VehicleType.objects.create(type_name="Boeing 777", max_passengers=300, seat_plan_json={}, standard_menu_json={})

        self.flight = Flight.objects.create(
            flight_number="TK1923",
            source_airport=self.ist,
            destination_airport=self.lhr,
            vehicle_type=self.vehicle,
            departure_time=timezone.now() + timedelta(days=1),
            duration_minutes=200,
            distance_km=2500
        )

        self.pilot = Pilot.objects.create(
            pilot_id="PLT01", name="Maverick", age=40, nationality="US", 
            allowed_range_km=10000, seniority_level="Sr", vehicle_restriction=self.vehicle
        )
        self.attendant = CabinAttendant.objects.create(
            attendant_id="CC01", name="Zeynep", age=25, nationality="TR", attendant_type="Jr"
        )

    def test_create_roster_successfully(self):
        roster = Roster.objects.create(
            flight=self.flight,
            created_at=timezone.now()
        )
        self.assertEqual(roster.flight.flight_number, "TK1923")

    def test_duplicate_roster_prevention(self):
        Roster.objects.create(flight=self.flight, created_at=timezone.now())
        
        with self.assertRaises(IntegrityError):
            Roster.objects.create(
                flight=self.flight, # AYNI UÇUŞ!
                created_at=timezone.now()
            )

    def test_assign_pilot_to_roster(self):
        roster = Roster.objects.create(flight=self.flight, created_at=timezone.now())
        
        assignment = RosterPilotAssignment.objects.create(
            roster=roster,
            pilot=self.pilot
        )
        self.assertEqual(assignment.pilot.name, "Maverick")

    def test_assign_cabin_crew_to_roster(self):
        roster = Roster.objects.create(flight=self.flight, created_at=timezone.now())
        
        assignment = RosterCabinAssignment.objects.create(
            roster=roster,
            attendant=self.attendant
        )
        self.assertEqual(assignment.attendant.name, "Zeynep")