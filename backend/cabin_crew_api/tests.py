from django.test import TestCase
from django.core.exceptions import ValidationError
from django.db.utils import IntegrityError
from cabin_crew_api.models import CabinAttendant
from common_api.models import Language

class CabinCrewApiTests(TestCase):
    def setUp(self):
        
        self.lang_en = Language.objects.create(name="English", code="EN")
        self.lang_tr = Language.objects.create(name="Turkish", code="TR")

    def test_create_valid_attendant(self):
       
        attendant = CabinAttendant.objects.create(
            attendant_id="CC001",
            name="Zeynep Yilmaz",
            age=25,
            nationality="Turkey",
            attendant_type="Senior", # Senior, Junior, Chef vb.
            gender="Female"
        )
        self.assertEqual(attendant.name, "Zeynep Yilmaz")

    def test_negative_age_validation(self):
       
        attendant = CabinAttendant(
            attendant_id="CC_ERR",
            name="Error Person",
            age=-5, # HATA!
            nationality="US",
            attendant_type="Junior"
        )
        with self.assertRaises(ValidationError):
            attendant.full_clean()

    def test_duplicate_attendant_id(self):
        
        CabinAttendant.objects.create(
            attendant_id="CC_UNIQ", name="Memur 1", age=22, nationality="TR", attendant_type="Jr"
        )
        
        with self.assertRaises(IntegrityError):
            CabinAttendant.objects.create(
                attendant_id="CC_UNIQ",
                name="Memur 2", age=28, nationality="UK", attendant_type="Sr"
            )

    def test_attendant_language_relation(self):
      
        attendant = CabinAttendant.objects.create(
            attendant_id="CC002", 
            name="Polyglot Paul", 
            age=30, 
            nationality="UK", 
            attendant_type="Chief"
        )
        
        # Many-to-Many 
        attendant.languages.add(self.lang_en)
        attendant.languages.add(self.lang_tr)
        
        
        self.assertEqual(attendant.languages.count(), 2)
        self.assertEqual(attendant.languages.first().code, "EN")