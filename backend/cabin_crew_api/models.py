from django.db import models
from common_api.models import VehicleType, Language

class CabinAttendant(models.Model):
    ATTENDANT_TYPES = [
        ('chief', 'Chief (Amir)'),
        ('regular', 'Regular (Memur)'),
        ('chef', 'Chef (Aşçı)'),
    ]
    #Benzersiz ID
    attendant_id = models.CharField(max_length=10, primary_key=True)
    #Temel bilgiler
    name = models.CharField(max_length=100)
    age = models.PositiveIntegerField()
    gender = models.CharField(max_length=10, null=True, blank=True)
    nationality = models.CharField(max_length=50)
    
    # Tip (Chief, Regular, Chef)
    attendant_type = models.CharField(max_length=10, choices=ATTENDANT_TYPES)
    
    #  Araç kısıtlaması 
    vehicle_restrictions = models.ManyToManyField(VehicleType, blank=True)
    
    # Bilinen diller
    languages = models.ManyToManyField(Language, blank=True)

    def __str__(self):
        return f"{self.name} ({self.attendant_type})"

#  Şeflere özel yemek tarifleri
class DishRecipe(models.Model):
    chef = models.ForeignKey(CabinAttendant, on_delete=models.CASCADE, related_name='recipes')
    recipe_name = models.CharField(max_length=100)
    
    def __str__(self):
        return self.recipe_name
