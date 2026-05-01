from django.test import TestCase
from farmers.models import Farmer
from messaging.models import Conversation, Message
from core.models import Ward, Village

class MessagingTests(TestCase):
    def setUp(self):
        self.ward = Ward.objects.create(name="Test Ward", district="Test District")
        self.village = Village.objects.create(name="Test Village", ward=self.ward)
        self.farmer = Farmer.objects.create(
            full_name="John Doe",
            phone="+255700000005",
            ward=self.ward,
            village=self.village
        )

    def test_conversation_and_message_creation(self):
        conversation = Conversation.objects.create(
            farmer=self.farmer,
            channel="sms",
            topic="Weather"
        )
        message = Message.objects.create(
            conversation=conversation,
            sender_type="farmer",
            content="Will it rain today?"
        )
        ai_reply = Message.objects.create(
            conversation=conversation,
            sender_type="ai",
            content="Yes, heavy rain is expected.",
            is_ai_response=True
        )
        self.assertEqual(conversation.messages.count(), 2)
        self.assertTrue(ai_reply.is_ai_response)
