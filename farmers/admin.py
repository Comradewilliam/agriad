from django.contrib import admin
from .models import Farmer, OTP, FarmerCrop

class FarmerCropInline(admin.TabularInline):
    model = FarmerCrop
    extra = 1

@admin.register(Farmer)
class FarmerAdmin(admin.ModelAdmin):
    list_display = ('full_name', 'phone', 'ward', 'village', 'farm_size', 'created_at')
    list_filter = ('ward', 'farm_size')
    search_fields = ('full_name', 'phone')
    inlines = [FarmerCropInline]
    readonly_fields = ('created_at', 'updated_at')
    exclude = ('crops',) # crops is now managed by the inline through FarmerCrop

@admin.register(OTP)
class OTPAdmin(admin.ModelAdmin):
    list_display = ('phone_number', 'code', 'is_used', 'expires_at')
    list_filter = ('is_used', 'expires_at')
    search_fields = ('phone_number', 'code')
