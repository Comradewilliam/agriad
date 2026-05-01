from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.utils import timezone
from core.decorators import officer_required
from django.contrib.auth.views import LoginView
from django.urls import reverse_lazy

class OfficerLoginView(LoginView):
    template_name = 'officers/login.html'
    redirect_authenticated_user = True
    
    def get_success_url(self):
        return reverse_lazy('officer_dashboard')

from farmers.models import Farmer
from tickets.models import Ticket
from advisory.models import KnowledgeArticle
from messaging.tasks import send_sms_task
from messaging.models import BroadcastMessage

@officer_required
def officer_dashboard(request):
    officer = request.user.officer_profile
    stats = {
        'total_farmers': Farmer.objects.count(),
        'ward_farmers': Farmer.objects.filter(ward=officer.working_ward).count() if officer.working_ward else 0,
        'open_tickets': Ticket.objects.filter(status='open').count(),
    }
    recent_tickets = Ticket.objects.filter(status='open').order_by('-created_at')[:5]
    return render(request, 'officers/dashboard.html', {'stats': stats, 'recent_tickets': recent_tickets})

@officer_required
def farmer_directory(request):
    officer = request.user.officer_profile
    # For MVP, restrict to officer's ward or show all for testing if logic permits
    farmers = Farmer.objects.filter(ward=officer.working_ward)
    return render(request, 'officers/farmer_directory.html', {'farmers': farmers})

@officer_required
def messaging_alerts(request):
    """ Targeted broadcast system """
    officer = request.user.officer_profile
    
    crops = Crop.objects.all()
    villages = Village.objects.filter(ward=officer.working_ward) if officer.working_ward else Village.objects.all()
    wards = Ward.objects.all()
    farmers = Farmer.objects.filter(ward=officer.working_ward) if officer.working_ward else Farmer.objects.all()
    
    if request.method == 'POST':
        content = request.POST.get('content')
        village_id = request.POST.get('village_id')
        ward_id = request.POST.get('ward_id')
        crop_id = request.POST.get('crop_id')
        farmer_id = request.POST.get('farmer_id')
        farm_size_min = request.POST.get('farm_size_min')
        farm_size_max = request.POST.get('farm_size_max')
        
        target_farmers = Farmer.objects.all()
        filters = {}
        
        if farmer_id:
            target_farmers = target_farmers.filter(id=farmer_id)
            filters['farmer'] = farmer_id
        if ward_id:
            target_farmers = target_farmers.filter(ward_id=ward_id)
            filters['ward'] = ward_id
        if village_id:
            target_farmers = target_farmers.filter(village_id=village_id)
            filters['village'] = village_id
        if crop_id:
            target_farmers = target_farmers.filter(crops__id=crop_id)
            filters['crop'] = crop_id
        if farm_size_min:
            target_farmers = target_farmers.filter(farm_size__gte=farm_size_min)
            filters['farm_size_min'] = farm_size_min
        if farm_size_max:
            target_farmers = target_farmers.filter(farm_size__lte=farm_size_max)
            filters['farm_size_max'] = farm_size_max

        action = request.POST.get('action', 'send')
        scheduled_for_str = request.POST.get('scheduled_for')
        
        # Determine status
        status = 'sending'
        if action == 'draft':
            status = 'draft'
        elif action == 'schedule' and scheduled_for_str:
            status = 'scheduled'
            
        phones = list(target_farmers.values_list('phone', flat=True))
        
        # AJAX preview requested
        if request.headers.get('x-requested-with') == 'XMLHttpRequest' and action == 'preview':
            from django.http import JsonResponse
            return JsonResponse({'recipient_count': len(phones)})
            
        if not phones and action != 'draft':
            messages.warning(request, "Hakuna mkulima aliyepatikana kwa vigezo hivi.")
            return redirect('officer_messaging')
            
        from django.utils.dateparse import parse_datetime
        scheduled_for = parse_datetime(scheduled_for_str) if scheduled_for_str else None
        if scheduled_for and timezone.is_naive(scheduled_for):
            scheduled_for = timezone.make_aware(scheduled_for, timezone.get_current_timezone())
        
        broadcast = BroadcastMessage.objects.create(
            officer=officer, content=content, target_filters=filters, 
            recipient_count=len(phones), status=status, scheduled_for=scheduled_for
        )
        
        if action == 'send':
            send_sms_task.delay(phones, content, broadcast_id=broadcast.id)
            messages.success(request, f"Ujumbe umetumwa kwa wakulima {len(phones)}.")
        elif action == 'schedule' and scheduled_for:
            messages.success(request, f"Ujumbe umepangwa kutumwa kwa wakulima {len(phones)} mnamo {scheduled_for.strftime('%Y-%m-%d %H:%M')}.")
        elif action == 'draft':
            messages.success(request, f"Ujumbe umehifadhiwa kama rasimu. Unawalenga wakulima {len(phones)}.")
            
        return redirect('officer_messaging')

    return render(request, 'officers/messaging.html', {
        'crops': crops,
        'villages': villages,
        'wards': wards,
        'farmers': farmers
    })

from officers.models import FarmerProgressNote, OfficialNotice, Officer, SeasonVisit, VisitRecord
from core.models import Crop, STAGE_CHOICES, Village, Ward

@officer_required
def content_manager(request):
    articles = KnowledgeArticle.objects.all().order_by('-created_at')
    crops = Crop.objects.all()
    wards = Ward.objects.all()
    
    if request.method == 'POST':
        title = request.POST.get('title')
        content_txt = request.POST.get('content')
        crop_id = request.POST.get('crop_id')
        stage_code = request.POST.get('stage')
        ward_id = request.POST.get('ward_id')
        
        advice = KnowledgeArticle.objects.create(
            title=title, 
            content=content_txt,
            crop_id=crop_id if crop_id else None,
            stage=stage_code if stage_code else None,
            target_ward_id=ward_id if ward_id else None,
            created_by=request.user.officer_profile
        )
        messages.success(request, f"Makala '{advice.title}' imehifadhiwa kikamilifu.")
        return redirect('officer_content')

    context = {
        'articles': articles,
        'crops': crops,
        'wards': wards,
        'stages': STAGE_CHOICES
    }
    return render(request, 'officers/content_manager.html', context)

@officer_required
def ticket_management(request):
    tickets = Ticket.objects.all().order_by('-created_at')
    return render(request, 'officers/tickets.html', {'tickets': tickets})

@officer_required
def ticket_claim(request, ticket_id):
    """Officer claims a ticket (open -> claimed)."""
    if request.method == 'POST':
        ticket = get_object_or_404(Ticket, id=ticket_id)
        if ticket.status == 'open':
            ticket.status = 'claimed'
            ticket.assigned_officer = request.user.officer_profile
            ticket.claimed_at = timezone.now()
            ticket.save()
            messages.success(request, f"Ticket #{ticket.id} imechukuliwa.")
        else:
            messages.warning(request, "Ticket hii tayari imechukuliwa.")
    return redirect('officer_tickets')

@officer_required
def ticket_resolve(request, ticket_id):
    """Officer replies to a ticket and resolves it (claimed -> replied -> resolved)."""
    if request.method == 'POST':
        ticket = get_object_or_404(Ticket, id=ticket_id)
        reply_message = request.POST.get('reply_message', '').strip()
        
        if reply_message:
            ticket.officer_reply = reply_message
            ticket.replied_at = timezone.now()
            ticket.status = 'replied'
            ticket.assigned_officer = request.user.officer_profile
            ticket.resolved_at = timezone.now()
            ticket.status = 'resolved'
            ticket.save()
            
            # Send SMS to farmer via Celery
            sms_body = f"BwanaShamba: Swali lako limejibiwa. Jibu: {reply_message}"
            send_sms_task.delay([ticket.farmer.phone], sms_body)
            messages.success(request, "Swala limejibiwa na ujumbe umetumwa kwa mkulima.")
        else:
            messages.error(request, "Jibu haliwezi kuwa wazi.")
    return redirect('officer_tickets')

from weather.models import WeatherRule
from .forms import WeatherRuleForm

@officer_required
def weather_rules_list(request):
    rules = WeatherRule.objects.all()
    return render(request, 'officers/weather_rules.html', {'rules': rules})

@officer_required
def weather_rule_create(request):
    if request.method == 'POST':
        form = WeatherRuleForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, "Kanuni ya hali ya hewa imeundwa kikamilifu.")
            return redirect('weather_rules_list')
    else:
        form = WeatherRuleForm()
    return render(request, 'officers/weather_rule_form.html', {'form': form, 'action': 'Unda'})

@officer_required
def weather_rule_update(request, pk):
    rule = get_object_or_404(WeatherRule, pk=pk)
    if request.method == 'POST':
        form = WeatherRuleForm(request.POST, instance=rule)
        if form.is_valid():
            form.save()
            messages.success(request, "Kanuni ya hali ya hewa imesasishwa kikamilifu.")
            return redirect('weather_rules_list')
    else:
        form = WeatherRuleForm(instance=rule)
    return render(request, 'officers/weather_rule_form.html', {'form': form, 'action': 'Sasisha'})

@officer_required
def weather_rule_delete(request, pk):
    rule = get_object_or_404(WeatherRule, pk=pk)
    if request.method == 'POST':
        rule.delete()
        messages.success(request, "Kanuni ya hali ya hewa imefutwa kikamilifu.")
        return redirect('weather_rules_list')
    return render(request, 'officers/weather_rule_confirm_delete.html', {'rule': rule})


from .forms import FarmerProgressNoteForm, SeasonVisitForm, VisitRecordForm


@officer_required
def visit_calendar(request):
    officer = request.user.officer_profile
    visits = SeasonVisit.objects.filter(officer=officer).select_related(
        'farmer', 'ward', 'village'
    ).order_by('scheduled_date')
    records = VisitRecord.objects.filter(officer=officer).select_related('farmer')[:10]
    return render(request, 'officers/visit_calendar.html', {'visits': visits, 'records': records})


@officer_required
def visit_create(request):
    officer = request.user.officer_profile
    if request.method == 'POST':
        form = SeasonVisitForm(request.POST, officer=officer)
        if form.is_valid():
            visit = form.save(commit=False)
            visit.officer = officer
            if not visit.ward and visit.farmer:
                visit.ward = visit.farmer.ward
            if not visit.village and visit.farmer:
                visit.village = visit.farmer.village
            visit.save()
            messages.success(request, "Ziara imepangwa kikamilifu.")
            return redirect('officer_visit_calendar')
    else:
        form = SeasonVisitForm(officer=officer)
    return render(request, 'officers/visit_form.html', {'form': form})


@officer_required
def visit_record_create(request, visit_id=None):
    officer = request.user.officer_profile
    visit = get_object_or_404(SeasonVisit, id=visit_id, officer=officer) if visit_id else None
    if request.method == 'POST':
        form = VisitRecordForm(request.POST, officer=officer)
        if form.is_valid():
            record = form.save(commit=False)
            record.officer = officer
            record.visit = visit
            record.save()
            if visit:
                visit.status = 'completed'
                visit.save(update_fields=['status', 'updated_at'])
            messages.success(request, "Taarifa ya ziara imehifadhiwa.")
            return redirect('officer_visit_calendar')
    else:
        initial = {}
        if visit:
            initial = {
                'farmer': visit.farmer,
                'visit_date': visit.scheduled_date,
            }
        form = VisitRecordForm(officer=officer, initial=initial)
    return render(request, 'officers/visit_record_form.html', {'form': form, 'visit': visit})


@officer_required
def farmer_support_history(request, farmer_id):
    officer = request.user.officer_profile
    farmer = get_object_or_404(Farmer, id=farmer_id)
    if officer.working_ward_id and farmer.ward_id != officer.working_ward_id:
        messages.error(request, "Huna ruhusa ya kuona mkulima huyu.")
        return redirect('farmer_directory')

    if request.method == 'POST':
        form = FarmerProgressNoteForm(request.POST)
        if form.is_valid():
            note = form.save(commit=False)
            note.officer = officer
            note.farmer = farmer
            note.save()
            messages.success(request, "Maendeleo ya mkulima yamehifadhiwa.")
            return redirect('officer_farmer_history', farmer_id=farmer.id)
    else:
        form = FarmerProgressNoteForm()

    conversations = farmer.conversations.prefetch_related('messages').order_by('-date')[:10]
    tickets = farmer.tickets.select_related('assigned_officer').order_by('-created_at')[:10]
    visit_records = farmer.visit_records.select_related('officer').order_by('-visit_date')[:10]
    progress_notes = farmer.progress_notes.select_related('officer', 'crop').order_by('-created_at')[:10]
    return render(request, 'officers/farmer_history.html', {
        'farmer': farmer,
        'form': form,
        'conversations': conversations,
        'tickets': tickets,
        'visit_records': visit_records,
        'progress_notes': progress_notes,
    })
