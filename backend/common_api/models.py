from django.db import models

# Havayolu Şirketleri (Ortak uçuşlar için) [cite: 42]
class Airline(models.Model):
    company_name = models.CharField(max_length=100, unique=True)
    # AANNNN formatının ilk 2 harfi
    company_code = models.CharField(max_length=2, unique=True, primary_key=True)

    def __str__(self):
        return self.company_name

# Havalimanları [cite: 36, 37]
class Airport(models.Model):
    code = models.CharField(max_length=3, primary_key=True) # AAA formatı
    name = models.CharField(max_length=255)
    city = models.CharField(max_length=100)
    country = models.CharField(max_length=100)

    def __str__(self):
        return f"{self.name} ({self.code})"

# Uçak Tipleri (EN KRİTİK ORTAK TABLO) [cite: 38-41]
class VehicleType(models.Model):
    type_name = models.CharField(max_length=100, unique=True) # Örn: "Boeing 737"
    # Koltuk planını ve menüyü JSON olarak saklayabiliriz
    seat_plan_json = models.JSONField(help_text="Koltuk planı JSON formatında")
    max_passengers = models.PositiveIntegerField()
    standard_menu_json = models.JSONField(help_text="Standart menü JSON")

    def __str__(self):
        return self.type_name

# Diller (Pilot ve Kabin Ekibi için ortak) [cite: 49, 59]
class Language(models.Model):
    name = models.CharField(max_length=50, unique=True) # Örn: "İngilizce"
    code = models.CharField(max_length=5, unique=True) # Örn: "en"

    def __str__(self):
        return self.name
