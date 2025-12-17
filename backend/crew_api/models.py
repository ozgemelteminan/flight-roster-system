from django.db import models
from common_api.models import VehicleType, Language

class Pilot(models.Model):
    SENIORITY_LEVELS = [
        ('senior', 'Senior'),
        ('junior', 'Junior'),
        ('trainee', 'Trainee'),
    ]
    pilot_id = models.CharField(max_length=10, primary_key=True) 
    name = models.CharField(max_length=100) 
    age = models.PositiveIntegerField() 
    gender = models.CharField(max_length=10, null=True, blank=True) 
    nationality = models.CharField(max_length=50) 
    
    # Tek araç kısıtlaması 
    vehicle_restriction = models.ForeignKey(VehicleType, on_delete=models.PROTECT)
    
    allowed_range_km = models.PositiveIntegerField(help_text="Maksimum izin verilen menzil") 
    seniority_level = models.CharField(max_length=10, choices=SENIORITY_LEVELS) 
    
    # Çoklu dil 
    languages = models.ManyToManyField(Language, blank=True)
    
    def __str__(self):
        return f"{self.name} ({self.pilot_id})"