from django.test import TestCase, override_settings
from django.urls import reverse

from core.models import Crop, User, Village, Ward
from farmers.models import Farmer
from officers.models import Officer
from tickets.models import Ticket
from weather.models import WeatherRule


@override_settings(
    ALLOWED_HOSTS=['testserver', 'localhost', '127.0.0.1'],
    AT_API_KEY='',
    CELERY_TASK_ALWAYS_EAGER=True,
    GEMINI_API_KEY='',
    OPENWEATHER_API_KEY='',
)
class ProductionSmokeTests(TestCase):
    def setUp(self):
        self.ward = Ward.objects.create(name='Kakonko Central', district='Kakonko')
        self.village = Village.objects.create(name='Kasanda', ward=self.ward)
        self.crop = Crop.objects.create(name='Mahindi')

        self.farmer_user = User.objects.create_user(
            username='255700000001',
            password='testpass123',
            is_farmer=True,
        )
        self.farmer = Farmer.objects.create(
            user=self.farmer_user,
            full_name='Asha Mkulima',
            phone='255700000001',
            ward=self.ward,
            village=self.village,
            farm_size=1.5,
        )
        self.farmer.crops.add(self.crop)

        self.officer_user = User.objects.create_user(
            username='officer@example.com',
            email='officer@example.com',
            password='testpass123',
            is_officer=True,
        )
        self.officer = Officer.objects.create(
            user=self.officer_user,
            name='Afisa Kilimo',
            phone='255700000002',
            working_ward=self.ward,
        )
        self.officer.working_villages.add(self.village)

    def test_public_and_farmer_entrypoints_boot(self):
        for url_name in ['landing_page', 'farmer_login_request', 'farmer_register']:
            response = self.client.get(reverse(url_name))
            self.assertLess(response.status_code, 500, url_name)
        response = self.client.get(reverse('health_check'))
        self.assertIn(response.status_code, [200, 503])

    def test_farmer_authenticated_pages_boot(self):
        self.client.force_login(self.farmer_user)

        for url_name in ['farmer_dashboard', 'farmer_profile', 'advisory_history', 'ai_chat_farmer']:
            response = self.client.get(reverse(url_name))
            self.assertLess(response.status_code, 500, url_name)

    def test_sms_and_ussd_webhooks_respond(self):
        sms_response = self.client.post(
            reverse('sms_webhook'),
            {'from': self.farmer.phone, 'text': 'Mahindi yangu yana tatizo gani?'},
        )
        self.assertEqual(sms_response.status_code, 200)

        ussd_response = self.client.post(
            reverse('ussd_webhook'),
            {
                'sessionId': 'session-1',
                'serviceCode': '*150*1#',
                'phoneNumber': self.farmer.phone,
                'text': '',
            },
        )
        self.assertEqual(ussd_response.status_code, 200)
        self.assertIn('CON', ussd_response.content.decode())

    def test_officer_ticket_broadcast_and_weather_pages_boot(self):
        self.client.force_login(self.officer_user)
        ticket = Ticket.objects.create(farmer=self.farmer, question='Naomba msaada wa mbolea')
        WeatherRule.objects.create(
            crop=self.crop,
            weather_condition='heat',
            operator='>',
            threshold_value=34,
            message_template='Joto ni kali kwa {farmer_name}.',
        )

        for url_name in [
            'officer_dashboard',
            'farmer_directory',
            'officer_messaging',
            'officer_tickets',
            'weather_rules_list',
        ]:
            response = self.client.get(reverse(url_name))
            self.assertLess(response.status_code, 500, url_name)

        claim_response = self.client.post(reverse('officer_ticket_claim', args=[ticket.id]))
        self.assertEqual(claim_response.status_code, 302)
        ticket.refresh_from_db()
        self.assertEqual(ticket.status, 'claimed')

        broadcast_response = self.client.post(
            reverse('officer_messaging'),
            {
                'content': 'Kesho kutakuwa na mafunzo ya kilimo.',
                'ward_id': str(self.ward.id),
                'action': 'draft',
            },
        )
        self.assertEqual(broadcast_response.status_code, 302)
