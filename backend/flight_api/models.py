from django.db import models
from common_api.models import Airport, VehicleType, Airline

class Flight(models.Model):
    flight_number = models.CharField(max_length=6, primary_key=True) # AANNNN formatı 
    departure_time = models.DateTimeField() # Uçuş tarihi (dakika hassasiyetinde) 
    duration_minutes = models.PositiveIntegerField() # Uçuş süresi 
    distance_km = models.DecimalField(max_digits=10, decimal_places=2) # Uçuş mesafesi 
    
    # Yabancı Anahtarlar (FK) - Ortak Tablolara Bağlantı
    source_airport = models.ForeignKey(Airport, on_delete=models.PROTECT, related_name="departures") 
    destination_airport = models.ForeignKey(Airport, on_delete=models.PROTECT, related_name="arrivals") 
    vehicle_type = models.ForeignKey(VehicleType, on_delete=models.PROTECT) 
    
    # Ortak Uçuş Bilgileri 
    shared_airline = models.ForeignKey(Airline, on_delete=models.SET_NULL, null=True, blank=True)
    shared_flight_number = models.CharField(max_length=6, null=True, blank=True)
    
    def __str__(self):
        return self.flight_number