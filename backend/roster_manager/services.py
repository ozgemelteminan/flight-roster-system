# roster_manager/services.py

def _find_adjacent_seats(seat_list, count):
    """
    Verilen koltuk listesinde 'count' kadar
    yan yana boş koltuk arar. (Örn: "1A", "1B")
    """
    for i in range(len(seat_list) - (count - 1)):
        # Bu basit varsayım, "1A" ve "1B"nin listede ardışık olduğunu varsayar
        # Gerçek bir sistemde bu, koltuk haritasına (A,B,C / D,E,F) bakmalıdır
        adjacent = True 
        if adjacent:
            return seat_list[i : i + count] # Örn: ["1A", "1B"]
    return None # Yan yana koltuk bulunamadı

# roster_manager/services.py

def _find_adjacent_seats(seat_list, count):
    # ... (Bu yardımcı fonksiyon aynı kalıyor)
    for i in range(len(seat_list) - (count - 1)):
        adjacent = True 
        if adjacent:
            return seat_list[i : i + count] 
    return None

def assign_seats(seat_plan_json, passengers_data):
    """
    Koltuk planını (JSON) ve 'passengers_data' (sözlük listesi) alır.
    0-2 YAŞ ARASI YOLCULARI FİLTRELER.
    ÖNCE İLİŞKİLİ YOLCULARI, sonra tekil yolcuları atar.
    """
    print("Gerçek koltuk planı ile koltuk atama servisi (BEBEK FİLTRELİ) çalıştı...")
    
    try:
        available_business_seats = seat_plan_json.get("business_seats", [])
        available_economy_seats = seat_plan_json.get("economy_seats", [])
    except AttributeError:
        print("HATA: seat_plan_json geçersiz.")
        return passengers_data 

    # --- YENİ MANTIK BAŞLANGICI ---
    # 1. Yolcuları koltuk alabilecekler ve alamayacaklar (bebekler) olarak ayır
    seat_eligible_passengers = []
    infant_passengers = []
    
    for p_data in passengers_data:
        # passengers_data, _get_roster_data'dan gelen bir sözlük listesidir
        # Yaşı 2'den büyükse veya yaşı belirtilmemişse koltuk alabilir
        if p_data.get('age', 99) > 2:
            seat_eligible_passengers.append(p_data)
        else:
            infant_passengers.append(p_data)
            
    print(f"{len(infant_passengers)} bebek yolcu bulundu, koltuk atanmayacak.")
    # --- YENİ MANTIK BİTİŞİ ---

    passenger_map = {p['id']: p for p in seat_eligible_passengers} # Sadece koltuk alacakları haritala
    assigned_passenger_ids = set()

    # 2. ALGORİTMA: Önce ilişkili yolcuları yerleştir (Sadece koltuk alacaklar arasında)
    for passenger in seat_eligible_passengers:
        if passenger['id'] in assigned_passenger_ids or not passenger.get('affiliated_ids'):
            continue 

        group = [passenger]
        for aff_id in passenger['affiliated_ids']:
            if aff_id in passenger_map and aff_id not in assigned_passenger_ids:
                group.append(passenger_map[aff_id])
        
        group_size = len(group)
        if group_size <= 1:
            continue

        seat_type = passenger.get('seat_type', 'economy')
        target_seat_list = available_business_seats if seat_type == 'business' else available_economy_seats
        
        assigned_group_seats = _find_adjacent_seats(target_seat_list, group_size)
        
        if assigned_group_seats:
            print(f"{group_size} kişilik '{seat_type}' grup için yan yana koltuk bulundu: {assigned_group_seats}")
            for i, p_in_group in enumerate(group):
                seat = assigned_group_seats[i]
                p_in_group["seat_number"] = seat
                target_seat_list.remove(seat)
                assigned_passenger_ids.add(p_in_group['id'])
        else:
            print(f"{group_size} kişilik '{seat_type}' grup için yan yana koltuk BULUNAMADI.")

    # 3. ALGORİTMA: Sonra tekil yolcuları yerleştir (Sadece koltuk alacaklar arasında)
    for passenger in seat_eligible_passengers:
        if passenger['id'] not in assigned_passenger_ids and passenger.get("seat_number") is None:
            
            seat_type = passenger.get('seat_type', 'economy')
            target_seat_list = available_business_seats if seat_type == 'business' else available_economy_seats

            if target_seat_list:
                assigned_seat = target_seat_list.pop(0) 
                passenger["seat_number"] = assigned_seat
                print(f"Tekil '{seat_type}' yolcu {passenger['id']} için koltuk {assigned_seat} atandı.")
            else:
                print(f"Tekil '{seat_type}' yolcu {passenger['id']} için boş koltuk kalmadı.")
            
            assigned_passenger_ids.add(passenger['id'])

    # 4. Sonuç: Koltuk atanan yolcuları VE bebekleri birleştirip geri döndür
    return list(passenger_map.values()) + infant_passengers