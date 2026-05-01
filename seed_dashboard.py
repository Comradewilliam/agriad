import os
import django
from datetime import date, timedelta

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
django.setup()

from core.models import User, Ward, Village, Crop
from farmers.models import Farmer, FarmerCrop
from officers.models import Officer, OfficialNotice
from advisory.models import KnowledgeArticle

def run():
    print("Seeding dynamic dashboard data...")
    
    # Ensure a ward and crops exist
    ward, _ = Ward.objects.get_or_create(name="Kakonko")
    village, _ = Village.objects.get_or_create(name="Itumbiko", ward=ward)
    
    maize, _ = Crop.objects.get_or_create(name="Mahindi")
    beans, _ = Crop.objects.get_or_create(name="Maharage")
    
    # Create an Officer if not exists
    officer_user, _ = User.objects.get_or_create(username="officer1", defaults={'is_officer': True})
    officer, _ = Officer.objects.get_or_create(
        user=officer_user,
        defaults={'name': 'Bwana Shamba Mkuu', 'working_ward': ward, 'phone': '0700000001'}
    )
    
    # Create Notices
    OfficialNotice.objects.get_or_create(
        officer=officer,
        title="Ruzuku ya Mbegu ya Wilaya",
        description="Maombi ya mbegu mpya za mahindi chotara sasa yako wazi katika ofisi ya kata.",
        notice_type='INVITATION',
        target_ward=ward
    )
    OfficialNotice.objects.get_or_create(
        officer=officer,
        title="Kampeni ya Chanjo",
        description="Chanjo ya mifugo dhidi ya FMD imepangwa kufanyika Jumatatu ijayo katika eneo lenu.",
        notice_type='PUBLIC',
        target_ward=ward
    )
    
    # Create Advice
    KnowledgeArticle.objects.get_or_create(
        title="Kuboresha Nitrojeni ya Udongo",
        content="Kulingana na kipimo chako cha hivi karibuni cha udongo huko Kakonko, tunapendekeza kuongeza matandazo ya kikaboni kwa 15%...",
        is_featured=True
    )
    KnowledgeArticle.objects.get_or_create(
        title="Usimamizi wa Wadudu wa Mahindi",
        content="Watingia hatua ya ukuaji, ni muhimu kukagua majani mara mbili kwa wiki ili kudhibiti viwavi mapema.",
        is_featured=True
    )

    # Link crops to existing farmers if any
    for farmer in Farmer.objects.all():
        FarmerCrop.objects.get_or_create(farmer=farmer, crop=maize, defaults={'stage': 'growth', 'progress_percentage': 45})
        FarmerCrop.objects.get_or_create(farmer=farmer, crop=beans, defaults={'stage': 'flowering', 'progress_percentage': 70})

    print("Seeding complete.")

if __name__ == '__main__':
    run()
