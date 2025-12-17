from django.test import TestCase
from unittest.mock import patch, MagicMock
from roster_manager.services import assign_seats

class AdvancedMockingTests(TestCase):

    def test_assign_seats_logic_with_infants_and_groups(self):
        
        print("\n🧪 Advanced Mocking Test Begins (Baby & Group Scenario)...")

        mock_seat_plan = {
            "business_seats": ["1A", "1B"],
            "economy_seats": ["10A", "10B", "10C", "10D"]
        }

        
        
        mock_passengers = [
           
            {
                "id": "P_DAD", "name": "Baba", "age": 35, "seat_type": "economy",
                "affiliated_ids": ["P_MOM"], "seat_number": None
            },
            {
                "id": "P_MOM", "name": "Anne", "age": 34, "seat_type": "economy",
                "affiliated_ids": ["P_DAD"], "seat_number": None
            },
            {
                "id": "P_BABY", "name": "Bebek", "age": 1, "seat_type": "economy",
                "affiliated_ids": [], "seat_number": None
            },
            {
                "id": "P_BIZ", "name": "Patron", "age": 50, "seat_type": "business",
                "affiliated_ids": [], "seat_number": None
            }
        ]

        
        results = assign_seats(mock_seat_plan, mock_passengers)

        result_map = {p['id']: p.get('seat_number') for p in results}

        print(f"   Elde Edilen Atamalar: {result_map}")

     

        # Check 1: Did Baby (P_BABY) get a car seat? 
        self.assertIsNone(result_map["P_BABY"], "ERROR: A seat has been assigned to the baby.!")
        print("   ✅ Baby check-up successful (Seat not assigned).")

        # Check 2: Are the parents (Father and Mother) sitting next to each other? 
        self.assertIn(result_map["P_DAD"], ["10A", "10B"])
        self.assertIn(result_map["P_MOM"], ["10A", "10B"])
        self.assertNotEqual(result_map["P_DAD"], result_map["P_MOM"]) 
        print("   ✅ Group control was successful (They sat next to each other).")

        # Check 3: Did the business class passenger sit in the correct seat?
     
        self.assertEqual(result_map["P_BIZ"], "1A", "ERROR: Business class passenger in the wrong seat..")
        print("   ✅ Single Business audit successful.")

     