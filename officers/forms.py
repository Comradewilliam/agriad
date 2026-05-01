from django import forms
from weather.models import WeatherRule
from .models import FarmerProgressNote, SeasonVisit, VisitRecord

class WeatherRuleForm(forms.ModelForm):
    class Meta:
        model = WeatherRule
        fields = ['weather_condition', 'crop', 'operator', 'threshold_value', 'threshold_string', 'message_template']
        widgets = {
            'weather_condition': forms.Select(attrs={'class': 'form-select'}),
            'crop': forms.Select(attrs={'class': 'form-select'}),
            'operator': forms.Select(attrs={'class': 'form-select'}),
            'threshold_value': forms.NumberInput(attrs={'class': 'form-control'}),
            'threshold_string': forms.TextInput(attrs={'class': 'form-control'}),
            'message_template': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
        }


class SeasonVisitForm(forms.ModelForm):
    class Meta:
        model = SeasonVisit
        fields = ['farmer', 'ward', 'village', 'scheduled_date', 'purpose', 'status', 'notes']
        widgets = {
            'farmer': forms.Select(attrs={'class': 'form-select'}),
            'ward': forms.Select(attrs={'class': 'form-select'}),
            'village': forms.Select(attrs={'class': 'form-select'}),
            'scheduled_date': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'purpose': forms.TextInput(attrs={'class': 'form-control'}),
            'status': forms.Select(attrs={'class': 'form-select'}),
            'notes': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
        }

    def __init__(self, *args, officer=None, **kwargs):
        super().__init__(*args, **kwargs)
        if officer and officer.working_ward:
            self.fields['farmer'].queryset = self.fields['farmer'].queryset.filter(ward=officer.working_ward)
            self.fields['ward'].queryset = self.fields['ward'].queryset.filter(id=officer.working_ward_id)
            self.fields['village'].queryset = self.fields['village'].queryset.filter(ward=officer.working_ward)


class VisitRecordForm(forms.ModelForm):
    class Meta:
        model = VisitRecord
        fields = ['farmer', 'visit_date', 'observations', 'recommendations', 'next_action']
        widgets = {
            'farmer': forms.Select(attrs={'class': 'form-select'}),
            'visit_date': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'observations': forms.Textarea(attrs={'class': 'form-control', 'rows': 4}),
            'recommendations': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
            'next_action': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
        }

    def __init__(self, *args, officer=None, **kwargs):
        super().__init__(*args, **kwargs)
        if officer and officer.working_ward:
            self.fields['farmer'].queryset = self.fields['farmer'].queryset.filter(ward=officer.working_ward)


class FarmerProgressNoteForm(forms.ModelForm):
    class Meta:
        model = FarmerProgressNote
        fields = ['crop', 'stage', 'progress_percentage', 'note', 'next_action']
        widgets = {
            'crop': forms.Select(attrs={'class': 'form-select'}),
            'stage': forms.Select(attrs={'class': 'form-select'}),
            'progress_percentage': forms.NumberInput(attrs={'class': 'form-control', 'min': 0, 'max': 100}),
            'note': forms.Textarea(attrs={'class': 'form-control', 'rows': 4}),
            'next_action': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
        }
