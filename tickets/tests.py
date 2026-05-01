from django.test import TestCase
from farmers.models import Farmer
from tickets.models import Ticket
from core.models import Ward, Village

class TicketTests(TestCase):
    def setUp(self):
        self.ward = Ward.objects.create(name="Test Ward", district="Test District")
        self.village = Village.objects.create(name="Test Village", ward=self.ward)
        self.farmer = Farmer.objects.create(
            full_name="Jane Doe",
            phone="+255700000006",
            ward=self.ward,
            village=self.village
        )

    def test_ticket_creation_and_status(self):
        ticket = Ticket.objects.create(
            farmer=self.farmer,
            question="My maize leaves are turning yellow."
        )
        self.assertEqual(ticket.status, "open")
        
        ticket.status = "claimed"
        ticket.save()
        self.assertEqual(ticket.status, "claimed")
