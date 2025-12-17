from django.db import models
from flight_api.models import Flight

class Passenger(models.Model):
    SEAT_TYPES = [
        ('business', 'Business'),
        ('economy', 'Economy'),
    ]
    # [cite: 68] Benzersiz ID
    passenger_id = models.CharField(max_length=10, primary_key=True)
    
    #  Hangi uçuşta olduğu
    flight = models.ForeignKey(Flight, on_delete=models.CASCADE, related_name='passengers')
    
    # [cite: 71] Temel bilgiler
    name = models.CharField(max_length=100)
    age = models.PositiveIntegerField()
    gender = models.CharField(max_length=10, null=True, blank=True)
    nationality = models.CharField(max_length=50)
    seat_type = models.CharField(max_length=10, choices=SEAT_TYPES)
    
    #  Koltuk numarası (Atanmamış olabilir)
    seat_number = models.CharField(max_length=4, null=True, blank=True)
    
    #  Bebekler için ebeveyn (Kendine referans veren ilişki)
    parent = models.ForeignKey('self', on_delete=models.SET_NULL, null=True, blank=True, related_name='infants')
    
    #  İlişkili yolcular (Yan yana oturmak isteyenler - ManyToMany, simetrik)
    affiliated_passengers = models.ManyToManyField('self', blank=True)

    def __str__(self):
        return f"{self.name} ({self.passenger_id})"
