from django.test import TestCase, Client
from django.urls import reverse
from unittest.mock import patch
from core.models import Crop, User, Village, Ward
from farmers.models import Farmer
from officers.models import FarmerProgressNote, Officer, SeasonVisit, VisitRecord
from tickets.models import Ticket


def make_officer_user(username='officer1', ward=None):
    user = User.objects.create_user(
        username=username, password='testpass', is_officer=True
    )
    officer = Officer.objects.create(
        user=user, name='Test Officer', phone='+255700111111',
        status='active', working_ward=ward
    )
    return user, officer


def make_farmer(phone='+255712222222', ward=None):
    user = User.objects.create_user(
        username=phone, password='testpass', is_farmer=True
    )
    farmer = Farmer.objects.create(
        user=user, full_name='Test Farmer', phone=phone, ward=ward
    )
    return farmer


class OfficerDashboardTest(TestCase):
    def setUp(self):
        self.client = Client()
        self.ward = Ward.objects.create(name='Kakonko Ward')
        self.officer_user, _ = make_officer_user(ward=self.ward)
        self.client.login(username='officer1', password='testpass')

    def test_dashboard_loads(self):
        response = self.client.get(reverse('officer_dashboard'))
        self.assertEqual(response.status_code, 200)

    def test_dashboard_unauthenticated_redirects(self):
        self.client.logout()
        response = self.client.get(reverse('officer_dashboard'))
        self.assertNotEqual(response.status_code, 200)


class OfficerTicketLifecycleTest(TestCase):
    def setUp(self):
        self.client = Client()
        self.ward = Ward.objects.create(name='Kakonko Ward')
        self.farmer = make_farmer(ward=self.ward)
        self.officer_user, self.officer = make_officer_user(ward=self.ward)
        self.client.login(username='officer1', password='testpass')
        self.ticket = Ticket.objects.create(farmer=self.farmer, question='Nini tatizo la nyanya?')

    def test_ticket_list_loads_with_data(self):
        response = self.client.get(reverse('officer_tickets'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Nini tatizo la nyanya?')

    def test_full_ticket_lifecycle(self):
        # Step 1: Claim
        self.client.post(reverse('officer_ticket_claim', args=[self.ticket.id]))
        self.ticket.refresh_from_db()
        self.assertEqual(self.ticket.status, 'claimed')
        self.assertIsNotNone(self.ticket.claimed_at)

        # Step 2: Resolve with reply
        with patch('messaging.tasks.send_sms_task.delay') as mock_sms:
            self.client.post(
                reverse('officer_ticket_resolve', args=[self.ticket.id]),
                {'reply_message': 'Nyunyiza dawa ya TIMOREX.'}
            )
        self.ticket.refresh_from_db()
        self.assertEqual(self.ticket.status, 'resolved')
        self.assertEqual(self.ticket.officer_reply, 'Nyunyiza dawa ya TIMOREX.')
        self.assertIsNotNone(self.ticket.resolved_at)
        mock_sms.assert_called_once()


class OfficerBroadcastMessagingTest(TestCase):
    def setUp(self):
        self.client = Client()
        self.ward = Ward.objects.create(name='Kakonko Ward')
        self.farmer = make_farmer(ward=self.ward)
        self.officer_user, _ = make_officer_user(ward=self.ward)
        self.client.login(username='officer1', password='testpass')

    def test_messaging_page_loads(self):
        response = self.client.get(reverse('officer_messaging'))
        self.assertEqual(response.status_code, 200)

    def test_broadcast_sms_queued(self):
        url = reverse('officer_messaging')
        with patch('messaging.tasks.send_sms_task.delay') as mock_delay:
            response = self.client.post(url, {
                'content': 'Onyo la hali ya hewa: mvua kubwa inatarajiwa.',
                'village_id': ''
            })
        mock_delay.assert_called_once()
        self.assertRedirects(response, url)


class OfficerVisitWorkflowTest(TestCase):
    def setUp(self):
        self.client = Client()
        self.ward = Ward.objects.create(name='Kakonko Ward')
        self.village = Village.objects.create(name='Kakonko Village', ward=self.ward)
        self.crop = Crop.objects.create(name='Mahindi')
        self.farmer = make_farmer(ward=self.ward)
        self.farmer.village = self.village
        self.farmer.save()
        self.farmer.crops.add(self.crop)
        self.officer_user, self.officer = make_officer_user(ward=self.ward)
        self.client.login(username='officer1', password='testpass')

    def test_visit_calendar_loads_and_visit_can_be_planned(self):
        response = self.client.get(reverse('officer_visit_calendar'))
        self.assertEqual(response.status_code, 200)

        response = self.client.post(reverse('officer_visit_create'), {
            'farmer': self.farmer.id,
            'ward': self.ward.id,
            'village': self.village.id,
            'scheduled_date': '2026-05-10',
            'purpose': 'Kukagua mahindi',
            'status': 'planned',
            'notes': 'Ziara ya msimu',
        })

        self.assertRedirects(response, reverse('officer_visit_calendar'))
        visit = SeasonVisit.objects.get()
        self.assertEqual(visit.officer, self.officer)
        self.assertEqual(visit.farmer, self.farmer)

    def test_visit_record_marks_visit_completed(self):
        visit = SeasonVisit.objects.create(
            officer=self.officer,
            farmer=self.farmer,
            ward=self.ward,
            village=self.village,
            scheduled_date='2026-05-10',
            purpose='Kukagua mahindi',
        )

        response = self.client.post(reverse('officer_visit_record_create_for_visit', args=[visit.id]), {
            'farmer': self.farmer.id,
            'visit_date': '2026-05-10',
            'observations': 'Mahindi yanaendelea vizuri.',
            'recommendations': 'Endelea kupalilia.',
            'next_action': 'Rudi baada ya wiki mbili.',
        })

        self.assertRedirects(response, reverse('officer_visit_calendar'))
        visit.refresh_from_db()
        self.assertEqual(visit.status, 'completed')
        self.assertEqual(VisitRecord.objects.count(), 1)

    def test_farmer_history_loads_and_progress_note_can_be_added(self):
        response = self.client.get(reverse('officer_farmer_history', args=[self.farmer.id]))
        self.assertEqual(response.status_code, 200)

        response = self.client.post(reverse('officer_farmer_history', args=[self.farmer.id]), {
            'crop': self.crop.id,
            'stage': 'growth',
            'progress_percentage': 55,
            'note': 'Mimea ina afya nzuri.',
            'next_action': 'Ongeza mbolea wiki ijayo.',
        })

        self.assertRedirects(response, reverse('officer_farmer_history', args=[self.farmer.id]))
        note = FarmerProgressNote.objects.get()
        self.assertEqual(note.farmer, self.farmer)
        self.assertEqual(note.officer, self.officer)
