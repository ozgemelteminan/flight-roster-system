from rest_framework import serializers
from .models import Passenger

class PassengerSerializer(serializers.ModelSerializer):
    class Meta:
        model = Passenger
        fields = [
            'passenger_id', 'flight', 'name', 'age', 'gender', 'nationality', 
            'seat_type', 'seat_number', 'parent', 'affiliated_passengers'
        ]