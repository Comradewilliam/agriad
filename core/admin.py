from django.contrib import admin
from .models import User, Ward, Village, Crop

admin.site.site_header = "BwanaShamba Main Administrator"
admin.site.site_title = "AgriAdvisory Admin"
admin.site.index_title = "Global System Control Overview"

@admin.register(User)
class CustomUserAdmin(admin.ModelAdmin):
    list_display = ('username', 'is_farmer', 'is_officer', 'is_superuser')
    search_fields = ('username',)
    list_filter = ('is_farmer', 'is_officer', 'is_superuser')

@admin.register(Ward)
class WardAdmin(admin.ModelAdmin):
    list_display = ('name', 'district')
    search_fields = ('name', 'district')

@admin.register(Village)
class VillageAdmin(admin.ModelAdmin):
    list_display = ('name', 'ward')
    list_filter = ('ward',)
    search_fields = ('name',)

@admin.register(Crop)
class CropAdmin(admin.ModelAdmin):
    list_display = ('name', 'description')
    search_fields = ('name',)
