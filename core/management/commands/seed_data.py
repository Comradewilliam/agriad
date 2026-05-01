from django.core.management.base import BaseCommand
from core.models import Ward, Village, Crop, User
import os
from decouple import config

class Command(BaseCommand):
    help = 'Seeds the database with initial wards, villages, and crops for Kakonko District'

    def handle(self, *args, **kwargs):
        self.stdout.write('Seeding data...')

        # Kakonko Wards and Villages Data
        ward_data = {
            'Kakonko': ['Kakonko', 'Mbizi', 'Muganza', 'Itumbiko'],
            'Kanyonza': ['Kanyonza'],
            'Kasanda': ['Kasanda', 'Chilambo', 'Kazilamihunda'],
            'Kasuga': ['Kasuga', 'Kinonko', 'Nyakayenzi'],
            'Katanga': ['Katanga', 'Ilabiro'],
            'Kiziguzigu': ['Kiziguzigu', 'Kiyobera', 'Ruyenzi', 'Kabingo'],
            'Mugunzu': ['Mugunzu', 'Kiduduye', 'Nyagwijima'],
            'Muhange': ['Muhange', 'Rubale'],
            'Gwarama': ['Gwarama'],
            'Gwanumpu': ['Gwanumpu', 'Bukirilo'],
            'Nyabibuye': ['Nyabibuye', 'Rumashi'],
            'Nyamtukuza': ['Nyamtukuza', 'Kinyinya', 'Chulazo'],
            'Rugenge': ['Rugenge', 'Kiga', 'Kasongati'],
        }

        # Seed Wards and Villages
        for ward_name, villages in ward_data.items():
            ward, created = Ward.objects.get_or_create(name=ward_name, district='Kakonko')
            if created:
                self.stdout.write(f"Created Ward: {ward_name}")
            
            for village_name in villages:
                village, v_created = Village.objects.get_or_create(name=village_name, ward=ward)
                if v_created:
                    self.stdout.write(f"  Created Village: {village_name}")

        # Seed Common Crops
        crops = [
            {'name': 'Maize', 'description': 'Staple food crop in Kakonko'},
            {'name': 'Beans', 'description': 'Important legume for protein and soil health'},
            {'name': 'Cassava', 'description': 'Drought-resistant root crop'},
            {'name': 'Bananas', 'description': 'Cash and food crop'},
            {'name': 'Sunflower', 'description': 'Oilseed cash crop'},
            {'name': 'Groundnuts', 'description': 'Cash crop and nutrition source'},
        ]

        for c in crops:
            crop, created = Crop.objects.get_or_create(name=c['name'], defaults={'description': c['description']})
            if created:
                self.stdout.write(f"Created Crop: {c['name']}")

        # Seed Admin User
        admin_pass = config('ADMIN_PASSWORD', default='admin123')
        if not User.objects.filter(username='admin').exists():
            User.objects.create_superuser('admin', 'admin@agriadvisory.local', admin_pass)
            self.stdout.write("Created superuser: admin")
        
        self.stdout.write(self.style.SUCCESS('Successfully seeded database!'))
