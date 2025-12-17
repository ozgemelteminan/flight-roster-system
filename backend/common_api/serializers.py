from rest_framework import serializers
from .models import VehicleType, Airport, Language, Airline
from django.contrib.auth.models import User

class VehicleTypeSerializer(serializers.ModelSerializer):
    class Meta:
        model = VehicleType
        fields = '__all__'
        
class AirportSerializer(serializers.ModelSerializer):
    class Meta:
        model = Airport
        fields = '__all__'

class LanguageSerializer(serializers.ModelSerializer):
    class Meta:
        model = Language
        fields = '__all__'

class AirlineSerializer(serializers.ModelSerializer):
    class Meta:
        model = Airline
        fields = '__all__'


class UserSerializer(serializers.ModelSerializer):
    # Şifre alanı sadece yazılabilir olsun (okunamasın)
    password = serializers.CharField(write_only=True)

    class Meta:
        model = User
        # Frontend'den gelecek alanlar
        fields = ('username', 'password', 'first_name', 'last_name', 'email')

    def create(self, validated_data):
        # Kullanıcıyı güvenli bir şekilde (şifreyi hashleyerek) oluştur
        user = User.objects.create_user(
            username=validated_data['username'],
            password=validated_data['password'],
            first_name=validated_data.get('first_name', ''),
            last_name=validated_data.get('last_name', ''),
            email=validated_data.get('email', '')
        )
        return user