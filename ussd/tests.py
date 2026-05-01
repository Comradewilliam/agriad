from unittest.mock import patch

from django.test import Client, TestCase
from django.urls import reverse

from core.models import Crop, Ward, Village
from farmers.models import Farmer


class USSDRegistrationTests(TestCase):
    def setUp(self):
        self.client = Client()
        self.url = reverse('ussd_webhook')
        self.phone = "+255712345678"
        self.ward = Ward.objects.create(name="Kakonko Ward", district="Kakonko")
        self.village = Village.objects.create(name="Kakonko Village", ward=self.ward)
        self.crop = Crop.objects.create(name="Mahindi")

    def post_ussd(self, text, phone=None):
        return self.client.post(self.url, {
            'sessionId': "123",
            'serviceCode': "*123#",
            'phoneNumber': phone or self.phone,
            'text': text,
        })

    def test_ussd_root_menu_for_unregistered_farmer(self):
        response = self.post_ussd("")

        self.assertContains(response, "CON Karibu BwanaShamba")
        self.assertContains(response, "1. Jisajili")

    @patch('ussd.views.verify_otp', return_value=(True, 'OK'))
    @patch('ussd.views.generate_and_send_otp')
    def test_ussd_full_registration_flow_with_otp(self, mock_generate_otp, mock_verify_otp):
        self.assertContains(self.post_ussd("1"), "Ingiza majina")
        self.assertContains(self.post_ussd("1*John Doe"), "Chagua kata")
        self.assertContains(self.post_ussd("1*John Doe*1"), "Chagua kijiji")
        self.assertContains(self.post_ussd("1*John Doe*1*1"), "Chagua mazao")
        self.assertContains(self.post_ussd("1*John Doe*1*1*1"), "ukubwa wa shamba")
        self.assertContains(self.post_ussd("1*John Doe*1*1*1*1.5"), "Chagua lugha")
        self.assertContains(self.post_ussd("1*John Doe*1*1*1*1.5*1"), "Ingiza OTP")

        response = self.post_ussd("1*John Doe*1*1*1*1.5*1*123456")

        self.assertContains(response, "END Usajili")
        farmer = Farmer.objects.get(phone=self.phone)
        self.assertEqual(farmer.full_name, "John Doe")
        self.assertEqual(farmer.ward, self.ward)
        self.assertEqual(farmer.village, self.village)
        self.assertEqual(farmer.farm_size, 1.5)
        self.assertEqual(list(farmer.crops.all()), [self.crop])
        mock_generate_otp.assert_called_once_with(self.phone)
        mock_verify_otp.assert_called_once_with(self.phone, "123456")

    @patch('ussd.views.analyze_and_respond_to_farmer')
    def test_registered_farmer_can_ask_advice(self, mock_analyze):
        mock_analyze.return_value = ("Palilia mapema na fuata ushauri wa afisa.", False, 1)
        farmer = Farmer.objects.create(
            full_name="Asha",
            phone=self.phone,
            ward=self.ward,
            village=self.village,
            farm_size=2,
        )
        farmer.crops.add(self.crop)

        self.assertContains(self.post_ussd(""), "2. Uliza swali")
        self.assertContains(self.post_ussd("2"), "Andika swali")

        response = self.post_ussd("2*Mahindi yangu yana majani ya njano")

        self.assertContains(response, "END Palilia mapema")
        mock_analyze.assert_called_once()
