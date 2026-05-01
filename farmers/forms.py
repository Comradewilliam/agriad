from django import forms
from .models import Farmer
from core.models import Ward, Village, Crop

class FarmerRegistrationForm(forms.ModelForm):
    # Additional logic for cascade dropdowns can be managed via JS
    class Meta:
        model = Farmer
        fields = [
            'full_name', 'phone', 'ward', 'village', 'gps_location',
            'latitude', 'longitude', 'crops', 'farm_size', 'notes',
            'language_preference',
        ]
        widgets = {
            'full_name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Jina Kamili (Full Name)'}),
            'phone': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Namba ya Simu'}),
            'ward': forms.Select(attrs={'class': 'form-select'}),
            'village': forms.Select(attrs={'class': 'form-select'}),
            'gps_location': forms.TextInput(attrs={'class': 'form-control', 'placeholder': '-4.567, 34.567 (Optional)'}),
            'latitude': forms.NumberInput(attrs={'class': 'form-control', 'placeholder': '-4.567', 'step': 'any'}),
            'longitude': forms.NumberInput(attrs={'class': 'form-control', 'placeholder': '34.567', 'step': 'any'}),
            'crops': forms.CheckboxSelectMultiple(attrs={'class': 'form-check-input'}),
            'farm_size': forms.NumberInput(attrs={'class': 'form-control', 'placeholder': 'e.g. 1.5, 4, 18', 'min': '0', 'step': 'any'}),
            'notes': forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'placeholder': 'Any additional information about your farm (Optional)'}),
            'language_preference': forms.Select(attrs={'class': 'form-select'}),
        }
        labels = {
            'full_name': 'Full Name',
            'phone': 'Phone Number',
            'ward': 'Ward',
            'village': 'Village',
            'gps_location': 'GPS Location (Latitude, Longitude)',
            'latitude': 'Latitude',
            'longitude': 'Longitude',
            'crops': 'Crops (Select up to 3)',
            'farm_size': 'Farm Size (Hectares)',
            'notes': 'Notes',
            'language_preference': 'Language',
        }

    def clean_crops(self):
        crops = self.cleaned_data.get('crops')
        if crops and crops.count() > 3:
            raise forms.ValidationError("You can select up to 3 crops only.")
        return crops

    def clean(self):
        cleaned_data = super().clean()
        latitude = cleaned_data.get('latitude')
        longitude = cleaned_data.get('longitude')
        gps_location = (cleaned_data.get('gps_location') or '').strip()

        if gps_location and (latitude is None or longitude is None):
            try:
                lat_text, lon_text = [part.strip() for part in gps_location.split(',', 1)]
                latitude = float(lat_text)
                longitude = float(lon_text)
                cleaned_data['latitude'] = latitude
                cleaned_data['longitude'] = longitude
            except (ValueError, TypeError):
                self.add_error('gps_location', 'Use latitude, longitude format, for example -4.567, 34.567.')

        if (latitude is None) ^ (longitude is None):
            raise forms.ValidationError('Latitude and longitude must be provided together.')

        if latitude is not None and not -90 <= latitude <= 90:
            self.add_error('latitude', 'Latitude must be between -90 and 90.')
        if longitude is not None and not -180 <= longitude <= 180:
            self.add_error('longitude', 'Longitude must be between -180 and 180.')

        return cleaned_data
