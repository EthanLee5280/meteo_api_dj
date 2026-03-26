import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'meteo_monitor.settings')
django.setup()

from datetime import datetime, timedelta
from django.utils import timezone
from alerts.models import WeatherAlert

# 清除现有数据
WeatherAlert.objects.all().delete()

# 创建测试数据
test_alerts = [
    {
        'alert_type': 'typhoon',
        'alert_level': 'red',
        'alert_name': '台风红色预警',
        'alert_description': '预计未来24小时内，沿海地区将受强台风影响，阵风可达12级以上，请做好防范准备。',
        'location': '广东省深圳市',
        'longitude': 114.0579,
        'latitude': 22.5431,
        'publisher': '深圳市气象局',
    },
    {
        'alert_type': 'rainstorm',
        'alert_level': 'orange',
        'alert_name': '暴雨橙色预警',
        'alert_description': '预计未来3小时内，本市部分地区降雨量将达50毫米以上，请注意防范。',
        'location': '上海市浦东新区',
        'longitude': 121.4737,
        'latitude': 31.2304,
        'publisher': '上海市气象局',
    },
    {
        'alert_type': 'high_temp',
        'alert_level': 'yellow',
        'alert_name': '高温黄色预警',
        'alert_description': '预计未来连续三天日最高气温将在35℃以上，请注意防暑降温。',
        'location': '湖北省武汉市',
        'longitude': 114.3054,
        'latitude': 30.5931,
        'publisher': '武汉市气象局',
    },
    {
        'alert_type': 'cold_wave',
        'alert_level': 'blue',
        'alert_name': '寒潮蓝色预警',
        'alert_description': '预计未来48小时内，气温将下降8℃以上，最低气温降至4℃以下，请注意保暖。',
        'location': '北京市朝阳区',
        'longitude': 116.4074,
        'latitude': 39.9042,
        'publisher': '北京市气象局',
    },
    {
        'alert_type': 'gale',
        'alert_level': 'orange',
        'alert_name': '大风橙色预警',
        'alert_description': '预计未来6小时内，平均风力可达10级以上，阵风11级以上，请注意防范。',
        'location': '山东省青岛市',
        'longitude': 120.3826,
        'latitude': 36.0671,
        'publisher': '青岛市气象局',
    },
    {
        'alert_type': 'fog',
        'alert_level': 'yellow',
        'alert_name': '大雾黄色预警',
        'alert_description': '预计未来12小时内，能见度小于500米，请注意交通安全。',
        'location': '江苏省南京市',
        'longitude': 118.7969,
        'latitude': 32.0603,
        'publisher': '南京市气象局',
    },
    {
        'alert_type': 'thunder',
        'alert_level': 'blue',
        'alert_name': '雷电蓝色预警',
        'alert_description': '预计未来6小时内可能发生雷电活动，可能会造成雷电灾害事故。',
        'location': '浙江省杭州市',
        'longitude': 120.1551,
        'latitude': 30.2741,
        'publisher': '杭州市气象局',
    },
    {
        'alert_type': 'sandstorm',
        'alert_level': 'orange',
        'alert_name': '沙尘暴橙色预警',
        'alert_description': '预计未来6小时内，可能出现强沙尘暴天气（能见度小于500米），请注意防护。',
        'location': '甘肃省兰州市',
        'longitude': 103.8343,
        'latitude': 36.0611,
        'publisher': '兰州市气象局',
    },
]

# 设置预警时间为今天
now = timezone.now()

for alert_data in test_alerts:
    alert_data['alert_time'] = now - timedelta(hours=now.hour - 8)  # 设置为今天8点
    WeatherAlert.objects.create(**alert_data)

print(f'成功创建 {len(test_alerts)} 条测试预警数据')
