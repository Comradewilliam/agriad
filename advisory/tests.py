from unittest.mock import Mock, patch

from django.test import TestCase, override_settings

from advisory.models import KnowledgeArticle
from advisory.services import analyze_and_respond_to_farmer, relevant_articles_for_farmer
from core.models import Crop, User, Village, Ward
from farmers.models import Farmer, FarmerCrop
from messaging.models import Conversation
from officers.models import Officer
from tickets.models import Ticket


class FakeGeminiResponse:
    def __init__(self, text):
        self.text = text


class FakeGeminiClient:
    def __init__(self, text):
        self.models = Mock()
        self.models.generate_content.return_value = FakeGeminiResponse(text)


@override_settings(GEMINI_API_KEY='', AT_API_KEY='', CELERY_TASK_ALWAYS_EAGER=True)
class AdvisoryServiceTests(TestCase):
    def setUp(self):
        self.ward = Ward.objects.create(name='Kakonko Central', district='Kakonko')
        self.village = Village.objects.create(name='Kasanda', ward=self.ward)
        self.crop = Crop.objects.create(name='Mahindi')
        self.other_crop = Crop.objects.create(name='Maharage')
        self.user = User.objects.create_user(username='255700000001', is_farmer=True)
        self.farmer = Farmer.objects.create(
            user=self.user,
            full_name='Asha Mkulima',
            phone='255700000001',
            ward=self.ward,
            village=self.village,
            farm_size=1.5,
            language_preference='sw',
        )
        self.farmer.crops.add(self.crop)
        FarmerCrop.objects.filter(farmer=self.farmer, crop=self.crop).update(stage='growth')
        self.officer_user = User.objects.create_user(username='officer@example.com', is_officer=True)
        self.officer = Officer.objects.create(
            user=self.officer_user,
            name='Afisa Kilimo',
            phone='255700000002',
            working_ward=self.ward,
        )

    @patch('advisory.services.notify_nearest_officer')
    def test_missing_ai_key_creates_ticket_and_reuses_duplicate(self, mock_notify):
        response, is_ticket, conversation_id = analyze_and_respond_to_farmer(
            self.farmer,
            'Majani ya mahindi yanakuwa ya njano',
            'sms',
        )

        self.assertTrue(is_ticket)
        self.assertIn('Afisa Kilimo', response)
        self.assertEqual(Ticket.objects.count(), 1)
        mock_notify.assert_called_once()

        second_response, second_is_ticket, second_conversation_id = analyze_and_respond_to_farmer(
            self.farmer,
            'Majani ya mahindi yanakuwa ya njano',
            'sms',
        )

        self.assertTrue(second_is_ticket)
        self.assertEqual(conversation_id, second_conversation_id)
        self.assertIn('Afisa Kilimo', second_response)
        self.assertEqual(Ticket.objects.count(), 1)

    @override_settings(GEMINI_API_KEY='test-key')
    @patch('advisory.services.genai.Client')
    def test_non_agriculture_response_includes_officer_contact(self, mock_client):
        mock_client.return_value = FakeGeminiClient('NON_AGRIC_FLAG')

        response, is_ticket, _ = analyze_and_respond_to_farmer(self.farmer, 'Bei ya simu ni ngapi?', 'web')

        self.assertFalse(is_ticket)
        self.assertEqual(Ticket.objects.count(), 0)
        self.assertIn('kilimo pekee', response)
        self.assertIn('Afisa Kilimo', response)

    @override_settings(GEMINI_API_KEY='test-key')
    @patch('advisory.services.genai.Client')
    def test_same_day_memory_reuses_conversation_without_id(self, mock_client):
        mock_client.return_value = FakeGeminiClient('Tumia mbolea kulingana na ushauri wa afisa.')

        _, _, first_conversation_id = analyze_and_respond_to_farmer(self.farmer, 'Swali la kwanza', 'web')
        _, _, second_conversation_id = analyze_and_respond_to_farmer(self.farmer, 'Swali la pili', 'web')

        self.assertEqual(first_conversation_id, second_conversation_id)
        self.assertEqual(Conversation.objects.count(), 1)
        self.assertEqual(Conversation.objects.first().messages.count(), 4)

    def test_relevant_articles_are_filtered_by_crop_stage_language_and_ward(self):
        matching = KnowledgeArticle.objects.create(
            title='Mahindi ukuaji',
            content='Palilia mahindi mapema.',
            crop=self.crop,
            stage='growth',
            target_ward=self.ward,
            language='sw',
            status='published',
        )
        KnowledgeArticle.objects.create(
            title='Draft',
            content='Should not show.',
            crop=self.crop,
            status='draft',
        )
        KnowledgeArticle.objects.create(
            title='Other crop',
            content='Should not show.',
            crop=self.other_crop,
            status='published',
        )

        articles = list(relevant_articles_for_farmer(self.farmer))

        self.assertIn(matching, articles)
        self.assertEqual(len(articles), 1)
