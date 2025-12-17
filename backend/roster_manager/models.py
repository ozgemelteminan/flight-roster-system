from django.db import models
from flight_api.models import Flight
from crew_api.models import Pilot
from cabin_crew_api.models import CabinAttendant
from passenger_api.models import Passenger

class Roster(models.Model):
    flight = models.OneToOneField(Flight, on_delete=models.CASCADE, primary_key=True)
    created_at = models.DateTimeField(auto_now_add=True)
    roster_json_export = models.JSONField(null=True, blank=True) 
    
    def __str__(self):
        return f"Roster for Flight {self.flight.flight_number}"

class RosterPilotAssignment(models.Model):
    roster = models.ForeignKey(Roster, on_delete=models.CASCADE, related_name="assigned_pilots")
    pilot = models.ForeignKey(Pilot, on_delete=models.CASCADE)
    
    class Meta:
        unique_together = ('roster', 'pilot')

class RosterCabinAssignment(models.Model):
    roster = models.ForeignKey(Roster, on_delete=models.CASCADE, related_name="assigned_cabin")
    attendant = models.ForeignKey(CabinAttendant, on_delete=models.CASCADE)

    class Meta:
        unique_together = ('roster', 'attendant')

class RosterPassenger(models.Model):
    roster = models.ForeignKey(Roster, on_delete=models.CASCADE, related_name="assigned_passengers")
    passenger = models.ForeignKey(Passenger, on_delete=models.CASCADE)
    assigned_seat = models.CharField(max_length=4, null=True, blank=True)

    class Meta:
        unique_together = ('roster', 'passenger')


