from django.shortcuts import render
from django.utils import timezone
from datetime import timedelta
from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from .models import WeatherAlert
from .serializers import WeatherAlertSerializer


class WeatherAlertViewSet(viewsets.ModelViewSet):
    """气象预警API视图集"""
    queryset = WeatherAlert.objects.all()
    serializer_class = WeatherAlertSerializer
    
    @action(detail=False, methods=['get'])
    def today(self, request):
        """获取当天的预警列表"""
        today = timezone.now().date()
        today_start = timezone.make_aware(timezone.datetime.combine(today, timezone.datetime.min.time()))
        today_end = timezone.make_aware(timezone.datetime.combine(today, timezone.datetime.max.time()))
        
        alerts = WeatherAlert.objects.filter(
            alert_time__range=(today_start, today_end)
        ).order_by('-alert_time')
        
        serializer = self.get_serializer(alerts, many=True)
        return Response(serializer.data)
    
    @action(detail=False, methods=['get'])
    def recent(self, request):
        """获取最近7天的预警列表"""
        seven_days_ago = timezone.now() - timedelta(days=7)
        alerts = WeatherAlert.objects.filter(
            alert_time__gte=seven_days_ago
        ).order_by('-alert_time')
        
        serializer = self.get_serializer(alerts, many=True)
        return Response(serializer.data)


def map_view(request):
    """地图首页视图"""
    return render(request, 'alerts/map.html')


def alert_manage_view(request):
    """预警数据管理页面视图"""
    return render(request, 'alerts/manage.html')
