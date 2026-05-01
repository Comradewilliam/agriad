import logging

import africastalking
from celery import shared_task
from django.conf import settings
from django.db import transaction
from django.utils import timezone

from farmers.models import Farmer
from .models import BroadcastMessage, MessageDeliveryReceipt

logger = logging.getLogger(__name__)


def broadcast_recipients(broadcast):
    filters = broadcast.target_filters or {}
    farmers = Farmer.objects.all()

    if filters.get('farmer'):
        farmers = farmers.filter(id=filters['farmer'])
    if filters.get('ward'):
        farmers = farmers.filter(ward_id=filters['ward'])
    if filters.get('village'):
        farmers = farmers.filter(village_id=filters['village'])
    if filters.get('crop'):
        farmers = farmers.filter(crops__id=filters['crop'])
    if filters.get('farm_size_min'):
        farmers = farmers.filter(farm_size__gte=filters['farm_size_min'])
    if filters.get('farm_size_max'):
        farmers = farmers.filter(farm_size__lte=filters['farm_size_max'])

    return list(farmers.exclude(phone='').values_list('phone', flat=True).distinct())


def summarize_delivery_statuses(statuses):
    summary = {}
    for status in statuses:
        key = status or 'Unknown'
        summary[key] = summary.get(key, 0) + 1
    return summary


def update_broadcast_summary(broadcast):
    statuses = list(broadcast.messagedeliveryreceipt_set.values_list('status', flat=True))
    if not statuses and broadcast.delivery_summary:
        statuses = [
            status
            for status, count in broadcast.delivery_summary.items()
            for _ in range(int(count or 0))
        ]

    summary = summarize_delivery_statuses(statuses)
    broadcast.delivery_summary = summary

    terminal_count = sum(summary.values())
    failed_count = sum(count for status, count in summary.items() if 'fail' in status.lower() or 'reject' in status.lower())
    if terminal_count >= broadcast.recipient_count:
        broadcast.status = 'failed' if failed_count == terminal_count and terminal_count else 'completed'
    broadcast.save(update_fields=['delivery_summary', 'status'])


@shared_task(bind=True, max_retries=3, default_retry_delay=60)
def send_sms_task(self, phone_numbers, message, broadcast_id=None):
    """
    Sends SMS asynchronously via Africa's Talking.
    phone_numbers: can be string or list of strings.
    """
    if isinstance(phone_numbers, str):
        phone_numbers = [phone_numbers]
    phone_numbers = [phone for phone in phone_numbers if phone]

    broadcast = BroadcastMessage.objects.filter(id=broadcast_id).first() if broadcast_id else None
    if broadcast and broadcast.status == 'completed':
        return {'status': 'skipped', 'reason': 'broadcast_already_completed'}

    if broadcast:
        broadcast.status = 'sending'
        broadcast.recipient_count = len(phone_numbers)
        broadcast.save(update_fields=['status', 'recipient_count'])

    if not phone_numbers:
        if broadcast:
            broadcast.status = 'failed'
            broadcast.delivery_summary = {'NoRecipient': 0}
            broadcast.save(update_fields=['status', 'delivery_summary'])
        return {'status': 'skipped', 'reason': 'no_recipients'}

    if not settings.AT_API_KEY or settings.AT_API_KEY == 'your_sandbox_api_key':
        if broadcast:
            broadcast.delivery_summary = {'Mocked': len(phone_numbers)}
            broadcast.status = 'completed'
            broadcast.save(update_fields=['delivery_summary', 'status'])
        logger.info('Mock SMS to %s: %s', phone_numbers, message)
        return {'status': 'mocked', 'message': message, 'to': phone_numbers}

    africastalking.initialize(settings.AT_USERNAME, settings.AT_API_KEY)
    sms = africastalking.SMS
    try:
        response = sms.send(message, phone_numbers)
        recipients = response.get('SMSMessageData', {}).get('Recipients', [])

        if broadcast:
            with transaction.atomic():
                for index, recipient in enumerate(recipients):
                    message_id = recipient.get('messageId') or f'broadcast-{broadcast.id}-{index}'
                    MessageDeliveryReceipt.objects.update_or_create(
                        message_id=message_id,
                        defaults={
                            'broadcast': broadcast,
                            'phone': recipient.get('number') or '',
                            'status': recipient.get('status', 'Sent'),
                        },
                    )
                update_broadcast_summary(broadcast)
        return response
    except Exception as exc:
        logger.exception("Africa's Talking SMS error")
        if broadcast and self.request.retries + 1 >= self.max_retries:
            broadcast.status = 'failed'
            broadcast.delivery_summary = {'Failed': len(phone_numbers)}
            broadcast.save(update_fields=['status', 'delivery_summary'])
        raise self.retry(exc=exc)


@shared_task
def process_scheduled_broadcasts_task():
    due_broadcasts = BroadcastMessage.objects.filter(
        status='scheduled',
        scheduled_for__lte=timezone.now(),
    ).order_by('scheduled_for')

    processed = 0
    for broadcast in due_broadcasts:
        phones = broadcast_recipients(broadcast)
        broadcast.recipient_count = len(phones)
        broadcast.status = 'sending'
        broadcast.save(update_fields=['recipient_count', 'status'])
        send_sms_task.delay(phones, broadcast.content, broadcast_id=broadcast.id)
        processed += 1

    return {'processed': processed}
