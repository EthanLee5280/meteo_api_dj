from django.urls import path, include
from rest_framework.routers import DefaultRouter
from . import views

router = DefaultRouter()
router.register(r'alerts', views.WeatherAlertViewSet)

urlpatterns = [
    path('api/', include(router.urls)),
    path('', views.map_view, name='map'),
    path('manage/', views.alert_manage_view, name='manage'),
]
