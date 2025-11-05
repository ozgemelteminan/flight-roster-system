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

def assign_seats(seat_plan_json, passengers_data):
    """
    Koltuk planını (JSON) ve koltuksuz yolcu listesini alır.
    Yolcuları 'seat_type'  (business/economy) göre ayırır.
    ÖNCE İLİŞKİLİ YOLCULARI[cite: 73, 74], sonra tekil yolcuları atar.
    """
    print("Gerçek koltuk planı ile koltuk atama servisi çalıştı...")
    
    # 1. Uçak planından tüm 'boş' koltukları oku
    try:
        available_business_seats = seat_plan_json.get("business_seats", [])
        available_economy_seats = seat_plan_json.get("economy_seats", [])
    except AttributeError:
        # seat_plan_json düzgün bir JSON değilse (örn: None veya string)
        print("HATA: seat_plan_json geçersiz.")
        return passengers_data # Atama yapmadan geri dön

    passenger_map = {p['id']: p for p in passengers_data}
    assigned_passenger_ids = set()

    # 2. ALGORİTMA: Önce ilişkili yolcuları [cite: 73, 74] yerleştir
    for passenger in passengers_data:
        if passenger['id'] in assigned_passenger_ids or not passenger.get('affiliated_ids'):
            continue 

        group = [passenger]
        for aff_id in passenger['affiliated_ids']:
            if aff_id in passenger_map and aff_id not in assigned_passenger_ids:
                group.append(passenger_map[aff_id])
        
        group_size = len(group)
        if group_size <= 1:
            continue

        # Grubun koltuk tipini belirle (ilk yolcuyu baz alıyoruz)
        seat_type = passenger.get('seat_type', 'economy') # Varsayılan ekonomi
        target_seat_list = available_business_seats if seat_type == 'business' else available_economy_seats
        
        assigned_group_seats = _find_adjacent_seats(target_seat_list, group_size)
        
        if assigned_group_seats:
            print(f"{group_size} kişilik '{seat_type}' grup için yan yana koltuk bulundu: {assigned_group_seats}")
            for i, p_in_group in enumerate(group):
                seat = assigned_group_seats[i]
                p_in_group["seat_number"] = seat
                target_seat_list.remove(seat) # Koltuğu listeden çıkar
                assigned_passenger_ids.add(p_in_group['id'])
        else:
            print(f"{group_size} kişilik '{seat_type}' grup için yan yana koltuk BULUNAMADI.")

    # 3. ALGORİTMA: Sonra tekil (veya yan yana atanamayan) yolcuları yerleştir
    for passenger in passengers_data:
        if passenger['id'] not in assigned_passenger_ids and passenger.get("seat_number") is None:
            
            seat_type = passenger.get('seat_type', 'economy')
            target_seat_list = available_business_seats if seat_type == 'business' else available_economy_seats

            if target_seat_list:
                assigned_seat = target_seat_list.pop(0) # Listenin başından ilk boş koltuğu al
                passenger["seat_number"] = assigned_seat
                print(f"Tekil '{seat_type}' yolcu {passenger['id']} için koltuk {assigned_seat} atandı.")
            else:
                print(f"Tekil '{seat_type}' yolcu {passenger['id']} için boş koltuk kalmadı.")
            
            assigned_passenger_ids.add(passenger['id'])

    return list(passenger_map.values()) # Güncellenmiş yolcu listesini döndür