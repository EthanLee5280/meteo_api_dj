from rest_framework import serializers
from .models import WeatherAlert


class WeatherAlertSerializer(serializers.ModelSerializer):
    """气象预警序列化器"""
    
    level_display = serializers.CharField(source='get_alert_level_display', read_only=True)
    type_display = serializers.CharField(source='get_alert_type_display', read_only=True)
    level_color = serializers.CharField(source='get_level_color', read_only=True)
    
    class Meta:
        model = WeatherAlert
        fields = [
            'id', 'alert_type', 'type_display', 'alert_level', 'level_display',
            'alert_name', 'alert_description', 'alert_time', 'location',
            'longitude', 'latitude', 'publisher', 'level_color',
            'created_at', 'updated_at'
        ]
        read_only_fields = ['created_at', 'updated_at']
