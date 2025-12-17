from django.db import models
# Diğer app'lerin modellerine bağlanmamız gerekecek
from flight_api.models import Flight
from crew_api.models import Pilot
# (Arkadaşının app'lerinden de import etmen gerekecek)
# from passenger_api.models import Passenger
from cabin_crew_api.models import CabinAttendant
from passenger_api.models import Passenger

# Ana Roster Kaydı
class Roster(models.Model):
    # Bir Roster, belirli bir uçuşa aittir [cite: 18]
    flight = models.OneToOneField(Flight, on_delete=models.CASCADE, primary_key=True)
    created_at = models.DateTimeField(auto_now_add=True)
    # Roster'ın JSON'a dökülmüş hali (NoSQL gereksinimi için)
    roster_json_export = models.JSONField(null=True, blank=True) 
    
    def __str__(self):
        return f"Roster for Flight {self.flight.flight_number}"

# O Roster'a atanan Pilotlar
class RosterPilotAssignment(models.Model):
    roster = models.ForeignKey(Roster, on_delete=models.CASCADE, related_name="assigned_pilots")
    pilot = models.ForeignKey(Pilot, on_delete=models.CASCADE)
    
    class Meta:
        # Bir pilot bir roster'a sadece bir kez eklenebilir
        unique_together = ('roster', 'pilot')

class RosterCabinAssignment(models.Model):
    roster = models.ForeignKey(Roster, on_delete=models.CASCADE, related_name="assigned_cabin")
    attendant = models.ForeignKey(CabinAttendant, on_delete=models.CASCADE)

    class Meta:
        # Bir ekip üyesi bir roster'a sadece bir kez eklenebilir
        unique_together = ('roster', 'attendant')

class RosterPassenger(models.Model):
    roster = models.ForeignKey(Roster, on_delete=models.CASCADE, related_name="assigned_passengers")
    passenger = models.ForeignKey(Passenger, on_delete=models.CASCADE)
    # Koltuk atama servisi tarafından atanan koltuğu burada saklayacağız
    assigned_seat = models.CharField(max_length=4, null=True, blank=True)

    class Meta:
        unique_together = ('roster', 'passenger')

# class RosterPassenger(models.Model):
#     roster = models.ForeignKey(Roster, on_delete=models.CASCADE, related_name="assigned_passengers")
#     passenger = models.ForeignKey(Passenger, on_delete=models.CASCADE)
#     assigned_seat = models.CharField(max_length=4, null=True, blank=True) # Koltuk ataması burada saklanır [cite: 26]
