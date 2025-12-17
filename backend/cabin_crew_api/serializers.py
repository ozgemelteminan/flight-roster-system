from rest_framework import serializers
from .models import CabinAttendant, DishRecipe

class DishRecipeSerializer(serializers.ModelSerializer):
    class Meta:
        model = DishRecipe
        fields = ['recipe_name'] # Sadece tarifi göster, şef ID'sini göstermeye gerek yok

class CabinAttendantSerializer(serializers.ModelSerializer):
    # 'recipes' alanını, şefe bağlı tarifleri gösterecek şekilde ayarla
    recipes = DishRecipeSerializer(many=True, read_only=True)
    
    class Meta:
        model = CabinAttendant
        fields = [
            'attendant_id', 'name', 'age', 'gender', 'nationality', 
            'attendant_type', 'vehicle_restrictions', 'languages', 'recipes'
        ]