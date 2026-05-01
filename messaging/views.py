from django.http import HttpResponse
from django.views.decorators.csrf import csrf_exempt
from farmers.models import Farmer
from advisory.services import analyze_and_respond_to_farmer
from messaging.tasks import send_sms_task, update_broadcast_summary

@csrf_exempt
def inbound_sms_webhook(request):
    """
    Africa's Talking inbound SMS endpoint.
    Retrieves the phone number and text, processes via AI, and queues SMS response.
    """
    if request.method == 'POST':
        phone = request.POST.get('from', '')
        text = request.POST.get('text', '')

        try:
            farmer = Farmer.objects.get(phone=phone)
            # Route to AI pipeline (returns response_text, is_ticket, conversation_id)
            response_text, is_ticket, _ = analyze_and_respond_to_farmer(farmer, text, channel='sms')
            
            # Send the response back asynchronously
            send_sms_task.delay(phone, response_text)
        except Farmer.DoesNotExist:
            send_sms_task.delay(phone, "Samahani, namba yako haijasajiliwa. (Unregistered).")

        return HttpResponse("OK", status=200)
    return HttpResponse("Invalid request", status=400)

@csrf_exempt
def delivery_receipt_webhook(request):
    """
    Africa's Talking SMS delivery receipt endpoint.
    Updates the MessageDeliveryReceipt with the status.
    """
    if request.method == 'POST':
        message_id = request.POST.get('id')
        status = request.POST.get('status')
        phone = request.POST.get('phoneNumber')
        
        if message_id and status:
            from .models import MessageDeliveryReceipt
            try:
                receipt = MessageDeliveryReceipt.objects.get(message_id=message_id)
                receipt.status = status
                receipt.save()
                if receipt.broadcast_id:
                    update_broadcast_summary(receipt.broadcast)
            except MessageDeliveryReceipt.DoesNotExist:
                # We might not have saved it (e.g., mock or non-broadcast messages)
                pass

        return HttpResponse("OK", status=200)
    return HttpResponse("Invalid request", status=400)
