from django.db import models
from common_api.models import VehicleType, Language

class Pilot(models.Model):
    SENIORITY_LEVELS = [
        ('senior', 'Senior'),
        ('junior', 'Junior'),
        ('trainee', 'Trainee'),
    ]
    pilot_id = models.CharField(max_length=10, primary_key=True) # [cite: 48]
    name = models.CharField(max_length=100) # [cite: 49]
    age = models.PositiveIntegerField() # [cite: 49]
    gender = models.CharField(max_length=10, null=True, blank=True) # [cite: 49]
    nationality = models.CharField(max_length=50) # [cite: 49]
    
    # Tek araç kısıtlaması [cite: 50]
    vehicle_restriction = models.ForeignKey(VehicleType, on_delete=models.PROTECT)
    
    allowed_range_km = models.PositiveIntegerField(help_text="Maksimum izin verilen menzil") # [cite: 51]
    seniority_level = models.CharField(max_length=10, choices=SENIORITY_LEVELS) # [cite: 52]
    
    # Çoklu dil [cite: 49]
    languages = models.ManyToManyField(Language, blank=True)
    
    def __str__(self):
        return f"{self.name} ({self.pilot_id})"