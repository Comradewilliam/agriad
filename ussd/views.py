from django.http import HttpResponse
from django.views.decorators.csrf import csrf_exempt

from advisory.services import analyze_and_respond_to_farmer, officer_contact_text
from core.models import Crop, User, Village, Ward
from farmers.models import Farmer
from farmers.services import generate_and_send_otp, verify_otp
from weather.models import WeatherAlert


def ussd_response(body):
    return HttpResponse(body, content_type='text/plain')


def numbered_options(queryset):
    return "\n".join([f"{idx}. {item.name}" for idx, item in enumerate(queryset, start=1)])


def get_choice(queryset, choice):
    try:
        index = int(choice) - 1
    except (TypeError, ValueError):
        return None
    items = list(queryset)
    if 0 <= index < len(items):
        return items[index]
    return None


def parse_crop_choices(crops, raw_choices):
    selected = []
    for part in raw_choices.replace(',', '*').split('*'):
        crop = get_choice(crops, part.strip())
        if crop and crop not in selected:
            selected.append(crop)
    return selected[:3]


def truncate_ussd(text, limit=420):
    if len(text) <= limit:
        return text
    return text[: limit - 3].rstrip() + '...'


def root_menu(is_registered):
    if not is_registered:
        return "CON Karibu BwanaShamba:\n1. Jisajili"
    return (
        "CON Karibu BwanaShamba:\n"
        "1. Wasifu wangu\n"
        "2. Uliza swali\n"
        "3. Hali ya hewa\n"
        "4. Msaada/Afisa"
    )


def registration_flow(phone_number, responses):
    wards = Ward.objects.order_by('name')[:9]
    crops = Crop.objects.order_by('name')[:9]

    if len(responses) == 1:
        return "CON Ingiza majina yako kamili:"

    if len(responses) == 2:
        if not responses[1].strip():
            return "CON Jina haliwezi kuwa wazi. Ingiza majina yako kamili:"
        return "CON Chagua kata yako:\n" + numbered_options(wards)

    if len(responses) == 3:
        ward = get_choice(wards, responses[2])
        if not ward:
            return "CON Chaguo la kata si sahihi. Chagua kata:\n" + numbered_options(wards)
        villages = Village.objects.filter(ward=ward).order_by('name')[:9]
        return "CON Chagua kijiji chako:\n" + numbered_options(villages)

    if len(responses) == 4:
        ward = get_choice(wards, responses[2])
        villages = Village.objects.filter(ward=ward).order_by('name')[:9] if ward else Village.objects.none()
        village = get_choice(villages, responses[3])
        if not village:
            return "CON Chaguo la kijiji si sahihi. Chagua kijiji:\n" + numbered_options(villages)
        return "CON Chagua mazao hadi 3 (mf. 1,2,3):\n" + numbered_options(crops)

    if len(responses) == 5:
        selected_crops = parse_crop_choices(crops, responses[4])
        if not selected_crops:
            return "CON Chagua angalau zao moja:\n" + numbered_options(crops)
        return "CON Ingiza ukubwa wa shamba kwa hekta (mf. 1.5):"

    if len(responses) == 6:
        try:
            farm_size = float(responses[5])
        except (TypeError, ValueError):
            return "CON Ukubwa wa shamba si sahihi. Ingiza namba, mf. 1.5:"
        if farm_size <= 0:
            return "CON Ukubwa wa shamba lazima uwe zaidi ya 0. Ingiza tena:"
        return "CON Chagua lugha:\n1. Kiswahili\n2. English"

    if len(responses) == 7:
        if responses[6] not in ['1', '2']:
            return "CON Chagua lugha:\n1. Kiswahili\n2. English"
        try:
            generate_and_send_otp(phone_number)
        except ValueError:
            pass
        return "CON Tumekutumia OTP kwa SMS. Ingiza OTP kuthibitisha:"

    if len(responses) == 8:
        success, message = verify_otp(phone_number, responses[7])
        if not success:
            return f"CON {message}\nIngiza OTP sahihi:"

        ward = get_choice(wards, responses[2])
        villages = Village.objects.filter(ward=ward).order_by('name')[:9] if ward else Village.objects.none()
        village = get_choice(villages, responses[3])
        selected_crops = parse_crop_choices(crops, responses[4])
        farm_size = float(responses[5])
        language = 'en' if responses[6] == '2' else 'sw'

        user, _ = User.objects.get_or_create(
            username=phone_number,
            defaults={'is_farmer': True},
        )
        if not user.is_farmer:
            user.is_farmer = True
            user.save(update_fields=['is_farmer'])

        farmer, created = Farmer.objects.update_or_create(
            phone=phone_number,
            defaults={
                'user': user,
                'full_name': responses[1].strip(),
                'ward': ward,
                'village': village,
                'farm_size': farm_size,
                'language_preference': language,
            },
        )
        farmer.crops.set(selected_crops)
        action = 'umekamilika' if created else 'umesasishwa'
        return f"END Usajili {action}. Karibu {farmer.full_name}."

    return "END Ombi si sahihi. Tafadhali anza tena."


def registered_flow(farmer, responses):
    if responses[0] == '1':
        crops = ', '.join(farmer.crops.values_list('name', flat=True)) or 'Hakuna'
        return truncate_ussd(
            f"END {farmer.full_name}\nKata: {farmer.ward or 'Haipo'}\nKijiji: {farmer.village or 'Haipo'}\nMazao: {crops}"
        )

    if responses[0] == '2':
        if len(responses) == 1:
            return "CON Andika swali lako la kilimo:"
        question = responses[1].strip()
        if not question:
            return "CON Swali haliwezi kuwa wazi. Andika swali lako:"
        answer, _, _ = analyze_and_respond_to_farmer(farmer, question, 'ussd')
        return "END " + truncate_ussd(answer)

    if responses[0] == '3':
        alert = WeatherAlert.objects.filter(farmer=farmer).order_by('-sent_timestamp').first()
        if alert:
            return "END " + truncate_ussd(alert.message)
        return "END Hakuna tahadhari mpya ya hali ya hewa leo."

    if responses[0] == '4':
        return "END Afisa wako: " + officer_contact_text(farmer, farmer.language_preference)

    return "END Chaguo si sahihi. Tafadhali jaribu tena."


@csrf_exempt
def ussd_callback(request):
    if request.method != 'POST':
        return HttpResponse("Invalid request", status=400)

    phone_number = request.POST.get("phoneNumber", "").strip()
    text = request.POST.get("text", "")
    responses = text.split("*") if text else []
    farmer = Farmer.objects.filter(phone=phone_number).select_related('ward', 'village').first()

    if not responses:
        return ussd_response(root_menu(is_registered=bool(farmer)))

    if farmer:
        return ussd_response(registered_flow(farmer, responses))

    if responses[0] == '1':
        return ussd_response(registration_flow(phone_number, responses))

    return ussd_response("END Tafadhali jisajili kwanza kwa kuchagua 1.")
