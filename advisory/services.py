from datetime import timedelta

from django.conf import settings
from django.db import models
from django.utils import timezone
from google import genai

from messaging.models import Conversation, Message
from tickets.models import Ticket
from .models import KnowledgeArticle


def get_farmer_context(farmer):
    crops = ", ".join([c.name for c in farmer.crops.all()]) if farmer.crops.exists() else "Unknown"
    return f"Crop(s): {crops}. Farm Size: {farmer.farm_size}. Ward: {farmer.ward.name if farmer.ward else 'Unknown'}."


def get_nearest_officer(farmer):
    if not farmer.ward:
        return None
    return farmer.ward.officers.filter(status='active').order_by('id').first()


def officer_contact_text(farmer, language=None):
    officer = get_nearest_officer(farmer)
    if officer:
        return f"{officer.name} ({officer.phone})"
    if language == 'en':
        return "the nearest agricultural office"
    return "ofisi ya kilimo iliyo karibu"


def get_or_create_same_day_conversation(farmer, channel, question_text, conversation_id=None):
    today = timezone.localdate()
    if conversation_id:
        return Conversation.objects.get(id=conversation_id, farmer=farmer)

    topic = question_text[:50] + ("..." if len(question_text) > 50 else "")
    conversation = (
        Conversation.objects.filter(farmer=farmer, channel=channel, date=today)
        .order_by('-id')
        .first()
    )
    if conversation:
        return conversation
    return Conversation.objects.create(farmer=farmer, channel=channel, topic=topic)


def relevant_articles_for_farmer(farmer):
    farmer_crop_ids = list(farmer.crops.values_list('id', flat=True))
    farmer_stages = list(farmer.crop_statuses.values_list('stage', flat=True))

    filters = models.Q(is_featured=True)
    if farmer_crop_ids:
        filters |= models.Q(crop_id__in=farmer_crop_ids)
    filters |= models.Q(crop__isnull=True)

    queryset = KnowledgeArticle.objects.filter(status='published').filter(filters)

    language = farmer.language_preference or 'sw'
    queryset = queryset.filter(models.Q(language=language) | models.Q(language='sw'))

    if farmer.ward_id:
        queryset = queryset.filter(models.Q(target_ward=farmer.ward) | models.Q(target_ward__isnull=True))
    else:
        queryset = queryset.filter(target_ward__isnull=True)

    if farmer_stages:
        queryset = queryset.filter(models.Q(stage__in=farmer_stages) | models.Q(stage__isnull=True))

    return queryset.select_related('crop', 'target_ward').distinct().order_by('-is_featured', '-created_at')[:5]


def create_or_get_open_ticket(farmer, question_text):
    cutoff = timezone.now() - timedelta(days=1)
    ticket = Ticket.objects.filter(
        farmer=farmer,
        question=question_text,
        status__in=['open', 'claimed'],
        created_at__gte=cutoff,
    ).first()
    if ticket:
        return ticket, False
    return Ticket.objects.create(farmer=farmer, question=question_text), True


def notify_nearest_officer(ticket, farmer, question_text):
    officer = get_nearest_officer(farmer)
    if not officer or not officer.phone:
        return

    from messaging.tasks import send_sms_task

    send_sms_task.delay(
        [officer.phone],
        f"[AgriAdvisory] Ticket #{ticket.id} mpya kutoka {farmer.phone}: {question_text[:100]}",
    )


def ticket_response(farmer, language):
    contact = officer_contact_text(farmer, language)
    if language == 'en':
        return (
            "BwanaShamba could not answer this safely. Your question has been forwarded "
            f"to an agricultural officer. You can also contact {contact} or visit the nearest agricultural office."
        )
    return (
        "BwanaShamba hawezi kujibu swali hili kwa uhakika. Swali lako limetumwa kwa afisa kilimo. "
        f"Unaweza pia kuwasiliana na {contact} au kutembelea ofisi ya kilimo iliyo karibu."
    )


def non_agriculture_response(farmer, language):
    contact = officer_contact_text(farmer, language)
    if language == 'en':
        return (
            "I can only answer agricultural questions. For other help, contact "
            f"{contact} or visit the nearest agricultural office."
        )
    return (
        "Ninaweza kujibu maswali ya kilimo pekee. Kwa msaada zaidi, wasiliana na "
        f"{contact} au tembelea ofisi ya kilimo iliyo karibu."
    )


def build_ai_contents(system_prompt, conversation, latest_message):
    contents = [
        {'role': 'user', 'parts': [{'text': system_prompt}]},
        {'role': 'model', 'parts': [{'text': 'Sawa, nimekuelewa. Nitasubiri swali lako.'}]},
    ]

    history = conversation.messages.exclude(id=latest_message.id).order_by('timestamp')[:20]
    for msg in history:
        role = 'model' if msg.sender_type == 'ai' else 'user'
        contents.append({'role': role, 'parts': [{'text': msg.content}]})

    contents.append({'role': 'user', 'parts': [{'text': f"Farmer's Question: {latest_message.content}"}]})
    return contents


def analyze_and_respond_to_farmer(farmer, question_text, channel, conversation_id=None):
    """
    Core AI pipeline.
    Returns (response_text, is_ticket_created, conversation_id)
    """
    conversation = get_or_create_same_day_conversation(farmer, channel, question_text, conversation_id)
    farmer_message = Message.objects.create(conversation=conversation, sender_type='farmer', content=question_text)

    language = 'en' if farmer.language_preference == 'en' else 'sw'
    language_name = 'English' if language == 'en' else 'Kiswahili'

    articles = relevant_articles_for_farmer(farmer)
    kb_context = "\n".join([f"- {article.title}: {article.content}" for article in articles])
    if not kb_context:
        kb_context = "No approved knowledge base article matched this farmer context."

    system_prompt = f"""You are BwanaShamba, a helpful agricultural assistant for farmers in Kakonko, Tanzania.
You MUST reply strictly in {language_name}. Keep answers very concise, max 2 sentences for SMS constraints.
Use only the farmer context and approved agriculture knowledge below. Do not invent unsupported guidance.
If the question is NOT related to agriculture, output 'NON_AGRIC_FLAG'.
If the question is complex, unsupported by the knowledge base, risky, or needs human verification, output 'LOW_CONFIDENCE_FLAG'.

Farmer Context:
{get_farmer_context(farmer)}

Approved Agriculture Knowledge:
{kb_context}
"""

    response_text = 'LOW_CONFIDENCE_FLAG'
    if settings.GEMINI_API_KEY:
        try:
            client = genai.Client(api_key=settings.GEMINI_API_KEY)
            response = client.models.generate_content(
                model='gemini-2.5-flash',
                contents=build_ai_contents(system_prompt, conversation, farmer_message),
            )
            response_text = response.text or 'LOW_CONFIDENCE_FLAG'
        except Exception:
            response_text = 'LOW_CONFIDENCE_FLAG'

    is_ticket = False

    if 'NON_AGRIC_FLAG' in response_text:
        final_response = non_agriculture_response(farmer, language)
    elif 'LOW_CONFIDENCE_FLAG' in response_text:
        ticket, created = create_or_get_open_ticket(farmer, question_text)
        if created:
            notify_nearest_officer(ticket, farmer, question_text)
        is_ticket = True
        final_response = ticket_response(farmer, language)
    else:
        final_response = response_text.strip()

    Message.objects.create(
        conversation=conversation,
        sender_type='ai',
        content=final_response,
        is_ai_response=True,
    )
    return final_response, is_ticket, conversation.id
