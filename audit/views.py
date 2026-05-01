import json
from django.shortcuts import render
from django.http import HttpResponse
from django.contrib.admin.views.decorators import staff_member_required
from reportlab.lib import colors
from reportlab.lib.pagesizes import letter, landscape
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph
from reportlab.lib.styles import getSampleStyleSheet
from .models import AuditLog

@staff_member_required
def audit_report(request):
    logs = AuditLog.objects.all().order_by('-timestamp')
    
    # Filter by date
    start_date = request.GET.get('start_date')
    end_date = request.GET.get('end_date')
    if start_date:
        logs = logs.filter(timestamp__date__gte=start_date)
    if end_date:
        logs = logs.filter(timestamp__date__lte=end_date)
        
    # Filter by actor
    actor = request.GET.get('actor')
    if actor:
        logs = logs.filter(actor__icontains=actor)
        
    # Filter by action type
    action_type = request.GET.get('action_type')
    if action_type:
        logs = logs.filter(action_type__icontains=action_type)
        
    # PDF Export
    if request.GET.get('export') == 'pdf':
        response = HttpResponse(content_type='application/pdf')
        response['Content-Disposition'] = 'attachment; filename="audit_logs.pdf"'
        
        doc = SimpleDocTemplate(response, pagesize=landscape(letter))
        elements = []
        
        styles = getSampleStyleSheet()
        title = Paragraph("Audit Logs Report", styles['Title'])
        elements.append(title)
        
        data = [['ID', 'User/Actor', 'Action Type', 'Details', 'Timestamp']]
        
        for log in logs[:1000]: # Limit to 1000 for PDF to avoid memory issues
            user_display = str(log.user.username) if log.user else str(log.actor)
            
            # Create a Paragraph for details so it wraps
            details_text = json.dumps(log.details)
            details_p = Paragraph(details_text, styles['Normal'])
            
            data.append([
                str(log.id),
                user_display,
                log.action_type,
                details_p,
                log.timestamp.strftime("%Y-%m-%d %H:%M:%S")
            ])
            
        table = Table(data, colWidths=[40, 100, 120, 360, 100])
        table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
            ('GRID', (0, 0), (-1, -1), 1, colors.black),
            ('VALIGN', (0, 0), (-1, -1), 'TOP'),
        ]))
        
        elements.append(table)
        doc.build(elements)
        
        return response

    context = {
        'logs': logs[:500], # limit display to 500
        'action_types': AuditLog.objects.values_list('action_type', flat=True).distinct()
    }
    return render(request, 'audit/audit_report.html', context)
