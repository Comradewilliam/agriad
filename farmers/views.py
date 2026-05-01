from django.shortcuts import render, redirect, get_object_or_404
from django.db import models
from django.contrib.auth import login
from django.contrib import messages
from django.urls import reverse
from core.models import User
from .models import Farmer
from .forms import FarmerRegistrationForm
from .services import generate_and_send_otp, verify_otp
from django.contrib.auth.views import LoginView
from django.contrib.auth.forms import AuthenticationForm
from django.contrib.auth.decorators import login_required

def farmer_login_request(request):
    """ Step 1: Farmer requests OTP """
    if request.method == 'POST':
        phone = request.POST.get('phone')
        if phone:
            try:
                generate_and_send_otp(phone)
                request.session['auth_phone'] = phone
                return redirect('farmer_verify_otp')
            except ValueError as e:
                messages.error(request, str(e))
                return redirect('farmer_login_request')
        messages.error(request, "Tafadhali weka namba yako ya simu. (Please enter your phone number.)")
    return render(request, 'farmers/login_request.html')

def farmer_verify_otp(request):
    """ Step 2: Farmer verifies OTP """
    phone = request.session.get('auth_phone')
    if not phone:
        return redirect('farmer_login_request')

    if request.method == 'POST':
        if 'resend' in request.POST:
            try:
                generate_and_send_otp(phone)
                messages.info(request, "Nenosiri jipya limetumwa. (A new OTP has been sent.)")
            except ValueError as e:
                messages.error(request, str(e))
            return redirect('farmer_verify_otp')

        code = request.POST.get('code')
        success, msg = verify_otp(phone, code)
        if success:
            # Check if farmer exists, otherwise redirect to registration
            try:
                farmer = Farmer.objects.get(phone=phone)
                # Ensure they have a User profile for Django session auth
                if not farmer.user:
                    user, _ = User.objects.get_or_create(username=phone, defaults={'is_farmer': True})
                    farmer.user = user
                    farmer.save()
                login(request, farmer.user)
                return redirect('farmer_dashboard')
            except Farmer.DoesNotExist:
                return redirect('farmer_register')
        else:
            messages.error(request, msg)
    
    return render(request, 'farmers/verify_otp.html', {'phone': phone})

from officers.models import OfficialNotice
from advisory.models import KnowledgeArticle
from .models import FarmerCrop

@login_required
def farmer_dashboard(request):
    try:
        farmer = request.user.farmer_profile
    except Farmer.DoesNotExist:
        return redirect('landing_page')
    
    # 1. Fetch Crop Statuses (Personalized Stages)
    crop_stats = farmer.crop_statuses.all().select_related('crop')
    if not crop_stats.exists() and farmer.crops.exists():
        for crop in farmer.crops.all():
            FarmerCrop.objects.get_or_create(farmer=farmer, crop=crop)
        crop_stats = farmer.crop_statuses.all().select_related('crop')

    # 2. Personalized Agronomy Advice
    # Build filter: Specific to farmer's crop+stage OR general featured advice
    crop_ids = [cs.crop.id for cs in crop_stats]
    advice_filter = models.Q(is_featured=True) # Basic fallback
    
    for cs in crop_stats:
        advice_filter |= (models.Q(crop=cs.crop) & (models.Q(stage=cs.stage) | models.Q(stage__isnull=True)))
    
    advice_list = KnowledgeArticle.objects.filter(advice_filter).filter(status='published').distinct().order_by('-created_at')[:5]

    # 3. Ward Notices (Localized)
    notices = OfficialNotice.objects.filter(is_active=True).filter(
        models.Q(target_ward=farmer.ward) | models.Q(target_ward__isnull=True)
    ).order_by('-created_at')[:3]
    
    # 4. Recent Weather Alerts
    from weather.models import WeatherAlert
    alerts = WeatherAlert.objects.filter(farmer=farmer).order_by('-sent_timestamp')[:2]
    
    # 5. Weather Info (Still dynamic but with better mock defaults)
    weather_data = {
        'location': farmer.ward.name if farmer.ward else "Kakonko",
        'temp': 28,
        'condition': 'Cloudy',
        'alert_title': 'Hali ya Hewa',
        'alert_msg': 'Hapa ndipo utakuwa unaona hali ya hewa katika eneo lako na kukusaidia kufanya maamuzi sahihi kwa wakati sahihi.',
        'is_mock': True
    }
    if alerts.exists():
        latest_alert = alerts[0]
        summary = latest_alert.weather_data.get('summary', {}) if latest_alert.weather_data else {}
        weather_data['alert_title'] = f"Tahadhari: {latest_alert.alert_type.capitalize()}"
        weather_data['alert_msg'] = latest_alert.message
        weather_data['temp'] = summary.get('max_temp') or summary.get('min_temp') or weather_data['temp']
        weather_data['condition'] = ', '.join(summary.get('conditions', [])[:2]) or weather_data['condition']
        weather_data['is_mock'] = False

    context = {
        'farmer': farmer,
        'crop_stats': crop_stats,
        'notices': notices,
        'advice_list': advice_list,
        'weather': weather_data,
        'alerts': alerts
    }
    return render(request, 'farmers/dashboard.html', context)

def farmer_register(request):
    """ Farmer Registration Screen """
    if request.method == 'POST':
        form = FarmerRegistrationForm(request.POST)
        if form.is_valid():
            farmer = form.save(commit=False)
            # Create core User instance for auth
            user, created = User.objects.get_or_create(username=farmer.phone, defaults={'is_farmer': True})
            farmer.user = user
            farmer.save()
            form.save_m2m() # save crops
            
            # Send OTP and redirect
            try:
                generate_and_send_otp(farmer.phone)
                messages.success(request, "Registration successful! Please verify your phone number.")
            except ValueError as e:
                messages.error(request, str(e))
            
            request.session['auth_phone'] = farmer.phone
            return redirect('farmer_verify_otp')
    else:
        form = FarmerRegistrationForm()
    
    return render(request, 'farmers/register.html', {'form': form})

@login_required
def farmer_profile(request):
    """ View/edit farmer profile """
    farmer = request.user.farmer_profile
    if request.method == 'POST':
        form = FarmerRegistrationForm(request.POST, instance=farmer)
        if form.is_valid():
            form.save()
            messages.success(request, "Wasifu umesasishwa kikamilifu.")
            return redirect('farmer_dashboard')
    else:
        form = FarmerRegistrationForm(instance=farmer)
    
    return render(request, 'farmers/profile.html', {'form': form, 'farmer': farmer})

@login_required
def update_crop_stage(request, pk):
    """ Update the stage and progress of a specific crop for the farmer """
    crop_status = get_object_or_404(FarmerCrop, pk=pk, farmer=request.user.farmer_profile)
    
    if request.method == 'POST':
        stage = request.POST.get('stage')
        progress = request.POST.get('progress')
        
        if stage:
            crop_status.stage = stage
        if progress:
            try:
                crop_status.progress_percentage = int(progress)
            except ValueError:
                pass
        
        crop_status.save()
        messages.success(request, f"Hatua ya {crop_status.crop.name} imesasishwa.")
        return redirect('farmer_dashboard')
    
    return redirect('farmer_dashboard')

@login_required
def advisory_history(request):
    farmer = request.user.farmer_profile
    conversations = farmer.conversations.all().order_by('-date')
    return render(request, 'farmers/advisory_history.html', {'conversations': conversations})

@login_required
def ai_chat_farmer(request, conversation_id=None):
    farmer = request.user.farmer_profile
    return render(request, 'farmers/ai_chat.html', {'farmer': farmer, 'conversation_id': conversation_id})

from django.http import JsonResponse
from core.models import Village

def load_villages(request):
    try:
        ward_id = request.GET.get('ward_id')
        if not ward_id:
            return JsonResponse([], safe=False)
        villages = Village.objects.filter(ward_id=ward_id).order_by('name')
        return JsonResponse(list(villages.values('id', 'name')), safe=False)
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=200, safe=False)

import json
from django.utils import timezone
from messaging.models import Conversation, Message
from advisory.services import analyze_and_respond_to_farmer
from django.shortcuts import get_object_or_404

@login_required
def api_farmer_chat_history(request):
    """ Fetch conversation history for a specific thread. """
    farmer = request.user.farmer_profile
    conversation_id = request.GET.get('conversation_id')
    
    messages_data = []
    if conversation_id:
        convo = get_object_or_404(Conversation, id=conversation_id, farmer=farmer)
        for msg in convo.messages.all().order_by('timestamp'):
            messages_data.append({
                'sender': msg.sender_type,
                'content': msg.content,
                'time': msg.timestamp.strftime('%H:%M'),
                'is_ai': msg.is_ai_response
            })
            
    return JsonResponse({'messages': messages_data})

@login_required
def api_farmer_chat_send(request):
    """ Process a new message from farmer through AI. """
    if request.method == 'POST':
        try:
            data = json.loads(request.body)
            question = data.get('question', '').strip()
            conversation_id = data.get('conversation_id')
            
            if not question:
                return JsonResponse({'error': 'Message cannot be empty.'}, status=400)
                
            farmer = request.user.farmer_profile
            
            response_text, is_ticket, new_conversation_id = analyze_and_respond_to_farmer(farmer, question, 'web', conversation_id)
            
            return JsonResponse({
                'reply': response_text,
                'is_ticket': is_ticket,
                'time': timezone.now().strftime('%H:%M'),
                'conversation_id': new_conversation_id
            })
        except Exception as e:
            import traceback
            traceback.print_exc()
            return JsonResponse({'error': str(e)}, status=500)
            
    return JsonResponse({'error': 'Invalid request method.'}, status=405)
