from django.contrib import admin
from .models import WeatherAlert


@admin.register(WeatherAlert)
class WeatherAlertAdmin(admin.ModelAdmin):
    list_display = ['alert_name', 'alert_type', 'alert_level', 'location', 'alert_time', 'publisher']
    list_filter = ['alert_type', 'alert_level', 'alert_time']
    search_fields = ['alert_name', 'location', 'publisher']
    date_hierarchy = 'alert_time'
