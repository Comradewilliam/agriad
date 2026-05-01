from django.shortcuts import render
from django.contrib.admin.views.decorators import staff_member_required
from farmers.models import Farmer
from officers.models import Officer
from messaging.models import Message, Conversation, BroadcastMessage
from tickets.models import Ticket
from weather.models import WeatherAlert
from django.db.models import Sum

@staff_member_required
def dashboard(request):
    total_farmers = Farmer.objects.count()
    total_officers = Officer.objects.count()
    
    # SMS / USSD traffic
    ussd_conversations = Conversation.objects.filter(channel='ussd').count()
    sms_conversations = Conversation.objects.filter(channel='sms').count()
    total_traffic = ussd_conversations + sms_conversations
    
    # AI answers
    ai_answers = Message.objects.filter(is_ai_response=True).count()
    
    # Messages Sent
    individual_messages = Message.objects.filter(sender_type__in=['ai', 'officer']).count()
    broadcast_agg = BroadcastMessage.objects.filter(status='completed').aggregate(Sum('recipient_count'))
    broadcast_messages = broadcast_agg['recipient_count__sum'] or 0
    messages_sent = individual_messages + broadcast_messages
    
    # Tickets
    open_tickets = Ticket.objects.filter(status='open').count()
    resolved_tickets = Ticket.objects.filter(status='resolved').count()
    
    # Weather Alerts
    weather_alerts = WeatherAlert.objects.count()

    context = {
        'total_farmers': total_farmers,
        'total_officers': total_officers,
        'messages_sent': messages_sent,
        'ai_answers': ai_answers,
        'open_tickets': open_tickets,
        'resolved_tickets': resolved_tickets,
        'weather_alerts': weather_alerts,
        'ussd_traffic': ussd_conversations,
        'sms_traffic': sms_conversations,
        'total_traffic': total_traffic,
    }
    return render(request, 'admin_panel/dashboard.html', context)

from django.shortcuts import redirect, get_object_or_404
from django.contrib import messages
from .forms import OfficerUserForm, OfficerProfileForm, SystemSettingForm, LandingPageContentForm
from .models import SystemSetting, LandingPageContent
from core.models import User

@staff_member_required
def officer_list(request):
    officers = Officer.objects.all().order_by('-created_at')
    return render(request, 'admin_panel/officer_list.html', {'officers': officers})

@staff_member_required
def officer_create(request):
    if request.method == 'POST':
        user_form = OfficerUserForm(request.POST)
        profile_form = OfficerProfileForm(request.POST)
        if user_form.is_valid() and profile_form.is_valid():
            user = user_form.save()
            profile = profile_form.save(commit=False)
            profile.user = user
            profile.save()
            profile_form.save_m2m() # for many to many like working_villages
            messages.success(request, 'Officer created successfully.')
            return redirect('admin_panel:officer_list')
    else:
        user_form = OfficerUserForm()
        profile_form = OfficerProfileForm()
    
    return render(request, 'admin_panel/officer_form.html', {
        'user_form': user_form,
        'profile_form': profile_form,
        'is_edit': False
    })

@staff_member_required
def officer_update(request, pk):
    officer = get_object_or_404(Officer, pk=pk)
    if request.method == 'POST':
        user_form = OfficerUserForm(request.POST, instance=officer.user)
        profile_form = OfficerProfileForm(request.POST, instance=officer)
        if user_form.is_valid() and profile_form.is_valid():
            user_form.save()
            profile_form.save()
            messages.success(request, 'Officer updated successfully.')
            return redirect('admin_panel:officer_list')
    else:
        user_form = OfficerUserForm(instance=officer.user)
        profile_form = OfficerProfileForm(instance=officer)
    
    return render(request, 'admin_panel/officer_form.html', {
        'user_form': user_form,
        'profile_form': profile_form,
        'is_edit': True,
        'officer': officer
    })

@staff_member_required
def setting_list(request):
    settings = SystemSetting.objects.all()
    return render(request, 'admin_panel/setting_list.html', {'settings': settings})

@staff_member_required
def setting_update(request, pk):
    setting = get_object_or_404(SystemSetting, pk=pk)
    if request.method == 'POST':
        form = SystemSettingForm(request.POST, instance=setting)
        if form.is_valid():
            form.save()
            messages.success(request, 'Setting updated successfully.')
            return redirect('admin_panel:setting_list')
    else:
        form = SystemSettingForm(instance=setting)
    return render(request, 'admin_panel/setting_form.html', {'form': form, 'setting': setting})

@staff_member_required
def landing_content_list(request):
    contents = LandingPageContent.objects.all()
    return render(request, 'admin_panel/landing_content_list.html', {'contents': contents})

@staff_member_required
def landing_content_create(request):
    if request.method == 'POST':
        form = LandingPageContentForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Content created successfully.')
            return redirect('admin_panel:landing_content_list')
    else:
        form = LandingPageContentForm()
    return render(request, 'admin_panel/landing_content_form.html', {'form': form})

@staff_member_required
def landing_content_update(request, pk):
    content = get_object_or_404(LandingPageContent, pk=pk)
    if request.method == 'POST':
        form = LandingPageContentForm(request.POST, instance=content)
        if form.is_valid():
            form.save()
            messages.success(request, 'Content updated successfully.')
            return redirect('admin_panel:landing_content_list')
    else:
        form = LandingPageContentForm(instance=content)
    return render(request, 'admin_panel/landing_content_form.html', {'form': form, 'content': content})

@staff_member_required
def landing_content_delete(request, pk):
    content = get_object_or_404(LandingPageContent, pk=pk)
    if request.method == 'POST':
        content.delete()
        messages.success(request, 'Content deleted successfully.')
        return redirect('admin_panel:landing_content_list')
    return render(request, 'admin_panel/landing_content_confirm_delete.html', {'content': content})

