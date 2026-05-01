from django.test import TestCase
from django.utils import timezone
from core.models import Ward, Village, Crop
from farmers.models import OTP, Farmer, FarmerCrop
import datetime

class OTPTests(TestCase):
    def test_otp_generation(self):
        otp = OTP.objects.create(
            phone_number="+255700000000",
            code="123456",
            expires_at=timezone.now() + datetime.timedelta(minutes=5)
        )
        self.assertEqual(otp.phone_number, "+255700000000")
        self.assertFalse(otp.is_used)

    def test_otp_expiry(self):
        otp = OTP.objects.create(
            phone_number="+255700000001",
            code="123456",
            expires_at=timezone.now() - datetime.timedelta(minutes=1)
        )
        self.assertTrue(otp.expires_at < timezone.now())

class FarmerRegistrationTests(TestCase):
    def setUp(self):
        self.ward = Ward.objects.create(name="Test Ward", district="Test District")
        self.village = Village.objects.create(name="Test Village", ward=self.ward)
        self.crop1 = Crop.objects.create(name="Maize")
        self.crop2 = Crop.objects.create(name="Beans")
        self.crop3 = Crop.objects.create(name="Tomato")
        self.crop4 = Crop.objects.create(name="Onion")

    def test_farmer_creation(self):
        farmer = Farmer.objects.create(
            full_name="John Doe",
            phone="+255700000002",
            ward=self.ward,
            village=self.village
        )
        self.assertEqual(farmer.full_name, "John Doe")
        
    def test_farmer_crops(self):
        farmer = Farmer.objects.create(
            full_name="Jane Doe",
            phone="+255700000003",
            ward=self.ward,
            village=self.village
        )
        FarmerCrop.objects.create(farmer=farmer, crop=self.crop1)
        FarmerCrop.objects.create(farmer=farmer, crop=self.crop2)
        FarmerCrop.objects.create(farmer=farmer, crop=self.crop3)
        self.assertEqual(farmer.crops.count(), 3)
