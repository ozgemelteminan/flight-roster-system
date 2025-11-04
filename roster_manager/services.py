# roster_manager/services.py
def assign_seats(seat_plan_json, passengers_data):
    """
    Koltuk planını ve koltuksuz yolcu listesini alır.
    Yolculara koltuk atar ve güncellenmiş listeyi döndürür.
    
    seat_plan_json Örneği: {"total_seats": 180, "economy_seats": ["1A", "1B", ...], ...}
    passengers_data Örneği: [{"id": "P101", "name": "Yolcu 1", "seat_number": null, "affiliated_ids": ["P102"]}, ...]
    """
    
    print("Koltuk atama servisi çalıştı...")
    
    # 1. Uçak planından tüm 'boş' koltukları bul
    # (Bu kısım, seat_plan_json'un yapısına göre detaylandırılmalı)
    # Şimdilik basit bir liste varsayalım:
    available_seats = ["1A", "1B", "1C", "2A", "2B", "2C"] # Örnek taklit veri
    
    passengers_with_seats = []
    
    # 2. ALGORİTMA: Önce ilişkili yolcuları (affiliated) yerleştir 
    # (Bu, algoritmanın daha karmaşık olacağı yer)
    
    # 3. ALGORİTMA: Sonra tekil yolcuları yerleştir (Basit Greedy Yaklaşım)
    for passenger in passengers_data:
        if passenger.get("seat_number") is None and available_seats:
            # İlk boş koltuğu al ve listeden çıkar
            assigned_seat = available_seats.pop(0) 
            passenger["seat_number"] = assigned_seat
            print(f"Yolcu {passenger['id']} için koltuk {assigned_seat} atandı.")
        
        passengers_with_seats.append(passenger)

    return passengers_with_seats