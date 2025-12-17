from rest_framework import serializers
from .models import Flight

class FlightSerializer(serializers.ModelSerializer):
    class Meta:
        model = Flight
        fields = '__all__'
        depth = 1  # İlişkili modelleri de dahil etmek için derinlik ayarı