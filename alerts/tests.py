from django.test import TestCase
from django.urls import reverse
from django.utils import timezone
from datetime import timedelta
from rest_framework.test import APIClient
from rest_framework import status
from .models import WeatherAlert


class WeatherAlertModelTest(TestCase):
    """气象预警模型测试"""
    
    def setUp(self):
        self.alert_data = {
            'alert_type': 'rainstorm',
            'alert_level': 'red',
            'alert_name': '暴雨红色预警',
            'alert_description': '预计未来3小时内降雨量将达100毫米以上',
            'alert_time': timezone.now(),
            'location': '北京市海淀区',
            'longitude': 116.31135,
            'latitude': 39.97546,
            'publisher': '北京市气象局'
        }
    
    def test_create_alert_success(self):
        """测试正常创建预警记录"""
        alert = WeatherAlert.objects.create(**self.alert_data)
        self.assertEqual(alert.alert_type, 'rainstorm')
        self.assertEqual(alert.alert_level, 'red')
        self.assertEqual(alert.alert_name, '暴雨红色预警')
        self.assertEqual(str(alert), '北京市海淀区 - 暴雨红色预警')
    
    def test_get_level_color_red(self):
        """测试获取红色预警颜色"""
        alert = WeatherAlert.objects.create(**self.alert_data)
        self.assertEqual(alert.get_level_color(), '#ff0000')
    
    def test_get_level_color_orange(self):
        """测试获取橙色预警颜色"""
        self.alert_data['alert_level'] = 'orange'
        alert = WeatherAlert.objects.create(**self.alert_data)
        self.assertEqual(alert.get_level_color(), '#ff8800')
    
    def test_get_level_color_yellow(self):
        """测试获取黄色预警颜色"""
        self.alert_data['alert_level'] = 'yellow'
        alert = WeatherAlert.objects.create(**self.alert_data)
        self.assertEqual(alert.get_level_color(), '#ffcc00')
    
    def test_get_level_color_blue(self):
        """测试获取蓝色预警颜色"""
        self.alert_data['alert_level'] = 'blue'
        alert = WeatherAlert.objects.create(**self.alert_data)
        self.assertEqual(alert.get_level_color(), '#0088ff')
    
    def test_get_level_color_invalid(self):
        """测试获取无效预警等级颜色"""
        alert = WeatherAlert(alert_level='invalid', alert_name='测试')
        self.assertEqual(alert.get_level_color(), '#999999')
    
    def test_auto_timestamps(self):
        """测试自动时间戳"""
        alert = WeatherAlert.objects.create(**self.alert_data)
        self.assertIsNotNone(alert.created_at)
        self.assertIsNotNone(alert.updated_at)
    
    def test_ordering_by_alert_time(self):
        """测试按预警时间倒序排列"""
        now = timezone.now()
        alert1 = WeatherAlert.objects.create(
            **{**self.alert_data, 'alert_time': now - timedelta(hours=1)}
        )
        alert2 = WeatherAlert.objects.create(
            **{**self.alert_data, 'alert_time': now}
        )
        alerts = WeatherAlert.objects.all()
        self.assertEqual(alerts[0], alert2)
        self.assertEqual(alerts[1], alert1)


class WeatherAlertAPITest(TestCase):
    """气象预警API测试"""
    
    def setUp(self):
        self.client = APIClient()
        self.now = timezone.now()
        self.alert_data = {
            'alert_type': 'typhoon',
            'alert_level': 'orange',
            'alert_name': '台风橙色预警',
            'alert_description': '预计台风将于今晚登陆',
            'alert_time': self.now.isoformat(),
            'location': '上海市浦东新区',
            'longitude': 121.4737,
            'latitude': 31.2304,
            'publisher': '上海市气象局'
        }
        self.alert = WeatherAlert.objects.create(
            alert_type='rainstorm',
            alert_level='yellow',
            alert_name='暴雨黄色预警',
            alert_description='预计未来6小时内将有暴雨',
            alert_time=self.now,
            location='广州市天河区',
            longitude=113.3245,
            latitude=23.1291,
            publisher='广州市气象局'
        )
    
    def test_list_alerts_success(self):
        """测试获取预警列表成功"""
        response = self.client.get('/api/alerts/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIsInstance(response.data, list)
        self.assertEqual(len(response.data), 1)
    
    def test_list_alerts_empty(self):
        """测试获取空预警列表"""
        WeatherAlert.objects.all().delete()
        response = self.client.get('/api/alerts/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 0)
    
    def test_create_alert_success(self):
        """测试创建预警成功"""
        response = self.client.post('/api/alerts/', self.alert_data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(WeatherAlert.objects.count(), 2)
        self.assertEqual(response.data['alert_type'], 'typhoon')
        self.assertEqual(response.data['alert_level'], 'orange')
    
    def test_retrieve_alert_success(self):
        """测试获取单个预警详情成功"""
        response = self.client.get(f'/api/alerts/{self.alert.id}/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['alert_type'], 'rainstorm')
        self.assertEqual(response.data['alert_level'], 'yellow')
    
    def test_retrieve_alert_not_found(self):
        """测试获取不存在的预警"""
        response = self.client.get('/api/alerts/99999/')
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)
    
    def test_update_alert_success(self):
        """测试更新预警成功"""
        update_data = {
            'alert_type': 'high_temp',
            'alert_level': 'red',
            'alert_name': '高温红色预警',
            'alert_description': '预计最高气温将达40度',
            'alert_time': self.now.isoformat(),
            'location': '深圳市南山区',
            'longitude': 113.9301,
            'latitude': 22.5329,
            'publisher': '深圳市气象局'
        }
        response = self.client.put(f'/api/alerts/{self.alert.id}/', update_data, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.alert.refresh_from_db()
        self.assertEqual(self.alert.alert_type, 'high_temp')
        self.assertEqual(self.alert.alert_level, 'red')
    
    def test_partial_update_alert_success(self):
        """测试部分更新预警成功"""
        update_data = {'alert_level': 'red'}
        response = self.client.patch(f'/api/alerts/{self.alert.id}/', update_data, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.alert.refresh_from_db()
        self.assertEqual(self.alert.alert_level, 'red')
        self.assertEqual(self.alert.alert_type, 'rainstorm')
    
    def test_delete_alert_success(self):
        """测试删除预警成功"""
        alert_id = self.alert.id
        response = self.client.delete(f'/api/alerts/{alert_id}/')
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
        self.assertEqual(WeatherAlert.objects.count(), 0)
    
    def test_delete_alert_not_found(self):
        """测试删除不存在的预警"""
        response = self.client.delete('/api/alerts/99999/')
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)


class WeatherAlertValidationTest(TestCase):
    """预警数据验证测试"""
    
    def setUp(self):
        self.client = APIClient()
        self.base_data = {
            'alert_type': 'rainstorm',
            'alert_level': 'yellow',
            'alert_name': '暴雨黄色预警',
            'alert_description': '测试描述',
            'alert_time': timezone.now().isoformat(),
            'location': '测试地点',
            'longitude': 116.0,
            'latitude': 39.0,
            'publisher': '测试单位'
        }
    
    def test_create_alert_missing_required_field(self):
        """测试缺少必填字段创建预警"""
        del self.base_data['alert_name']
        response = self.client.post('/api/alerts/', self.base_data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('alert_name', response.data)
    
    def test_create_alert_invalid_alert_type(self):
        """测试无效的预警类型"""
        self.base_data['alert_type'] = 'invalid_type'
        response = self.client.post('/api/alerts/', self.base_data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
    
    def test_create_alert_invalid_alert_level(self):
        """测试无效的预警等级"""
        self.base_data['alert_level'] = 'purple'
        response = self.client.post('/api/alerts/', self.base_data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
    
    def test_create_alert_empty_alert_name(self):
        """测试预警名称为空"""
        self.base_data['alert_name'] = ''
        response = self.client.post('/api/alerts/', self.base_data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
    
    def test_create_alert_empty_description(self):
        """测试预警描述为空"""
        self.base_data['alert_description'] = ''
        response = self.client.post('/api/alerts/', self.base_data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
    
    def test_create_alert_empty_location(self):
        """测试预警地点为空"""
        self.base_data['location'] = ''
        response = self.client.post('/api/alerts/', self.base_data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
    
    def test_create_alert_empty_publisher(self):
        """测试发布单位为空"""
        self.base_data['publisher'] = ''
        response = self.client.post('/api/alerts/', self.base_data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)


class WeatherAlertBoundaryTest(TestCase):
    """边界值测试"""
    
    def setUp(self):
        self.client = APIClient()
        self.base_data = {
            'alert_type': 'rainstorm',
            'alert_level': 'yellow',
            'alert_name': '测试预警',
            'alert_description': '测试描述',
            'alert_time': timezone.now().isoformat(),
            'location': '测试地点',
            'longitude': 116.0,
            'latitude': 39.0,
            'publisher': '测试单位'
        }
    
    def test_longitude_boundary_min(self):
        """测试经度最小边界值(-180)"""
        self.base_data['longitude'] = -180.0
        response = self.client.post('/api/alerts/', self.base_data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
    
    def test_longitude_boundary_max(self):
        """测试经度最大边界值(180)"""
        self.base_data['longitude'] = 180.0
        response = self.client.post('/api/alerts/', self.base_data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
    
    def test_latitude_boundary_min(self):
        """测试纬度最小边界值(-90)"""
        self.base_data['latitude'] = -90.0
        response = self.client.post('/api/alerts/', self.base_data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
    
    def test_latitude_boundary_max(self):
        """测试纬度最大边界值(90)"""
        self.base_data['latitude'] = 90.0
        response = self.client.post('/api/alerts/', self.base_data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
    
    def test_alert_name_max_length(self):
        """测试预警名称最大长度(100字符)"""
        self.base_data['alert_name'] = '测' * 100
        response = self.client.post('/api/alerts/', self.base_data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
    
    def test_alert_name_exceed_max_length(self):
        """测试预警名称超过最大长度"""
        self.base_data['alert_name'] = '测' * 101
        response = self.client.post('/api/alerts/', self.base_data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
    
    def test_location_max_length(self):
        """测试预警地点最大长度(200字符)"""
        self.base_data['location'] = '地' * 200
        response = self.client.post('/api/alerts/', self.base_data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
    
    def test_location_exceed_max_length(self):
        """测试预警地点超过最大长度"""
        self.base_data['location'] = '地' * 201
        response = self.client.post('/api/alerts/', self.base_data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
    
    def test_publisher_max_length(self):
        """测试发布单位最大长度(100字符)"""
        self.base_data['publisher'] = '单' * 100
        response = self.client.post('/api/alerts/', self.base_data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
    
    def test_publisher_exceed_max_length(self):
        """测试发布单位超过最大长度"""
        self.base_data['publisher'] = '单' * 101
        response = self.client.post('/api/alerts/', self.base_data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)


class WeatherAlertTodayActionTest(TestCase):
    """今日预警API测试"""
    
    def setUp(self):
        self.client = APIClient()
        self.now = timezone.now()
        self.today_start = timezone.make_aware(
            timezone.datetime.combine(self.now.date(), timezone.datetime.min.time())
        )
    
    def test_get_today_alerts_success(self):
        """测试获取今日预警成功"""
        alert = WeatherAlert.objects.create(
            alert_type='rainstorm',
            alert_level='yellow',
            alert_name='今日暴雨预警',
            alert_description='今日有暴雨',
            alert_time=self.now,
            location='测试地点',
            longitude=116.0,
            latitude=39.0,
            publisher='测试单位'
        )
        response = self.client.get('/api/alerts/today/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)
        self.assertEqual(response.data[0]['alert_name'], '今日暴雨预警')
    
    def test_get_today_alerts_empty(self):
        """测试今日无预警"""
        response = self.client.get('/api/alerts/today/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 0)
    
    def test_get_today_alerts_exclude_yesterday(self):
        """测试今日预警不包含昨天的数据"""
        yesterday = self.now - timedelta(days=1)
        WeatherAlert.objects.create(
            alert_type='rainstorm',
            alert_level='yellow',
            alert_name='昨日暴雨预警',
            alert_description='昨日有暴雨',
            alert_time=yesterday,
            location='测试地点',
            longitude=116.0,
            latitude=39.0,
            publisher='测试单位'
        )
        WeatherAlert.objects.create(
            alert_type='typhoon',
            alert_level='red',
            alert_name='今日台风预警',
            alert_description='今日有台风',
            alert_time=self.now,
            location='测试地点',
            longitude=116.0,
            latitude=39.0,
            publisher='测试单位'
        )
        response = self.client.get('/api/alerts/today/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)
        self.assertEqual(response.data[0]['alert_name'], '今日台风预警')
    
    def test_get_today_alerts_ordering(self):
        """测试今日预警按时间倒序排列"""
        WeatherAlert.objects.create(
            alert_type='rainstorm',
            alert_level='yellow',
            alert_name='早间预警',
            alert_description='早间预警',
            alert_time=self.today_start + timedelta(hours=8),
            location='测试地点',
            longitude=116.0,
            latitude=39.0,
            publisher='测试单位'
        )
        WeatherAlert.objects.create(
            alert_type='typhoon',
            alert_level='red',
            alert_name='晚间预警',
            alert_description='晚间预警',
            alert_time=self.today_start + timedelta(hours=20),
            location='测试地点',
            longitude=116.0,
            latitude=39.0,
            publisher='测试单位'
        )
        response = self.client.get('/api/alerts/today/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 2)
        self.assertEqual(response.data[0]['alert_name'], '晚间预警')
        self.assertEqual(response.data[1]['alert_name'], '早间预警')


class WeatherAlertRecentActionTest(TestCase):
    """最近7天预警API测试"""
    
    def setUp(self):
        self.client = APIClient()
        self.now = timezone.now()
    
    def test_get_recent_alerts_success(self):
        """测试获取最近7天预警成功"""
        for i in range(3):
            WeatherAlert.objects.create(
                alert_type='rainstorm',
                alert_level='yellow',
                alert_name=f'预警{i+1}',
                alert_description=f'描述{i+1}',
                alert_time=self.now - timedelta(days=i),
                location='测试地点',
                longitude=116.0,
                latitude=39.0,
                publisher='测试单位'
            )
        response = self.client.get('/api/alerts/recent/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 3)
    
    def test_get_recent_alerts_exclude_old(self):
        """测试最近7天预警不包含超过7天的数据"""
        WeatherAlert.objects.create(
            alert_type='rainstorm',
            alert_level='yellow',
            alert_name='8天前预警',
            alert_description='8天前预警',
            alert_time=self.now - timedelta(days=8),
            location='测试地点',
            longitude=116.0,
            latitude=39.0,
            publisher='测试单位'
        )
        WeatherAlert.objects.create(
            alert_type='typhoon',
            alert_level='red',
            alert_name='3天前预警',
            alert_description='3天前预警',
            alert_time=self.now - timedelta(days=3),
            location='测试地点',
            longitude=116.0,
            latitude=39.0,
            publisher='测试单位'
        )
        response = self.client.get('/api/alerts/recent/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)
        self.assertEqual(response.data[0]['alert_name'], '3天前预警')
    
    def test_get_recent_alerts_boundary_7_days(self):
        """测试刚好7天的预警是否包含"""
        WeatherAlert.objects.create(
            alert_type='rainstorm',
            alert_level='yellow',
            alert_name='刚好7天前预警',
            alert_description='刚好7天前预警',
            alert_time=self.now - timedelta(days=7) + timedelta(minutes=1),
            location='测试地点',
            longitude=116.0,
            latitude=39.0,
            publisher='测试单位'
        )
        response = self.client.get('/api/alerts/recent/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)
    
    def test_get_recent_alerts_empty(self):
        """测试最近7天无预警"""
        response = self.client.get('/api/alerts/recent/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 0)
    
    def test_get_recent_alerts_ordering(self):
        """测试最近预警按时间倒序排列"""
        WeatherAlert.objects.create(
            alert_type='rainstorm',
            alert_level='yellow',
            alert_name='5天前预警',
            alert_description='5天前预警',
            alert_time=self.now - timedelta(days=5),
            location='测试地点',
            longitude=116.0,
            latitude=39.0,
            publisher='测试单位'
        )
        WeatherAlert.objects.create(
            alert_type='typhoon',
            alert_level='red',
            alert_name='1天前预警',
            alert_description='1天前预警',
            alert_time=self.now - timedelta(days=1),
            location='测试地点',
            longitude=116.0,
            latitude=39.0,
            publisher='测试单位'
        )
        response = self.client.get('/api/alerts/recent/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 2)
        self.assertEqual(response.data[0]['alert_name'], '1天前预警')
        self.assertEqual(response.data[1]['alert_name'], '5天前预警')


class WeatherAlertSerializerTest(TestCase):
    """序列化器测试"""
    
    def setUp(self):
        self.client = APIClient()
        self.alert = WeatherAlert.objects.create(
            alert_type='rainstorm',
            alert_level='red',
            alert_name='暴雨红色预警',
            alert_description='预计未来3小时内降雨量将达100毫米以上',
            alert_time=timezone.now(),
            location='北京市海淀区',
            longitude=116.31135,
            latitude=39.97546,
            publisher='北京市气象局'
        )
    
    def test_serializer_contains_display_fields(self):
        """测试序列化器包含显示字段"""
        response = self.client.get(f'/api/alerts/{self.alert.id}/')
        self.assertIn('level_display', response.data)
        self.assertIn('type_display', response.data)
        self.assertIn('level_color', response.data)
    
    def test_serializer_level_display_correct(self):
        """测试预警等级显示文本正确"""
        response = self.client.get(f'/api/alerts/{self.alert.id}/')
        self.assertEqual(response.data['level_display'], '红色预警')
    
    def test_serializer_type_display_correct(self):
        """测试预警类型显示文本正确"""
        response = self.client.get(f'/api/alerts/{self.alert.id}/')
        self.assertEqual(response.data['type_display'], '暴雨')
    
    def test_serializer_level_color_correct(self):
        """测试预警等级颜色正确"""
        response = self.client.get(f'/api/alerts/{self.alert.id}/')
        self.assertEqual(response.data['level_color'], '#ff0000')
    
    def test_serializer_read_only_fields(self):
        """测试只读字段不能修改"""
        update_data = {
            'alert_type': 'typhoon',
            'alert_level': 'orange',
            'alert_name': '台风橙色预警',
            'alert_description': '测试',
            'alert_time': timezone.now().isoformat(),
            'location': '测试地点',
            'longitude': 116.0,
            'latitude': 39.0,
            'publisher': '测试单位',
            'created_at': '2000-01-01T00:00:00Z',
            'updated_at': '2000-01-01T00:00:00Z'
        }
        response = self.client.put(f'/api/alerts/{self.alert.id}/', update_data, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertNotEqual(response.data['created_at'], '2000-01-01T00:00:00Z')


class WeatherAlertAllTypesTest(TestCase):
    """所有预警类型测试"""
    
    def setUp(self):
        self.client = APIClient()
        self.base_data = {
            'alert_level': 'yellow',
            'alert_name': '测试预警',
            'alert_description': '测试描述',
            'alert_time': timezone.now().isoformat(),
            'location': '测试地点',
            'longitude': 116.0,
            'latitude': 39.0,
            'publisher': '测试单位'
        }
    
    def test_all_alert_types(self):
        """测试所有预警类型都能正常创建"""
        alert_types = [
            'typhoon', 'rainstorm', 'snowstorm', 'cold_wave', 'gale',
            'sandstorm', 'high_temp', 'drought', 'thunder', 'hail',
            'frost', 'fog', 'haze', 'road_icing', 'other'
        ]
        for alert_type in alert_types:
            self.base_data['alert_type'] = alert_type
            response = self.client.post('/api/alerts/', self.base_data, format='json')
            self.assertEqual(response.status_code, status.HTTP_201_CREATED,
                           f'预警类型 {alert_type} 创建失败')


class WeatherAlertAllLevelsTest(TestCase):
    """所有预警等级测试"""
    
    def setUp(self):
        self.client = APIClient()
        self.base_data = {
            'alert_type': 'rainstorm',
            'alert_name': '测试预警',
            'alert_description': '测试描述',
            'alert_time': timezone.now().isoformat(),
            'location': '测试地点',
            'longitude': 116.0,
            'latitude': 39.0,
            'publisher': '测试单位'
        }
    
    def test_all_alert_levels(self):
        """测试所有预警等级都能正常创建"""
        alert_levels = ['red', 'orange', 'yellow', 'blue']
        for level in alert_levels:
            self.base_data['alert_level'] = level
            response = self.client.post('/api/alerts/', self.base_data, format='json')
            self.assertEqual(response.status_code, status.HTTP_201_CREATED,
                           f'预警等级 {level} 创建失败')


class WeatherAlertDataIsolationTest(TestCase):
    """测试数据隔离"""
    
    def setUp(self):
        self.client = APIClient()
        self.now = timezone.now()
    
    def test_multiple_alerts_independent(self):
        """测试多个预警数据相互独立"""
        alert1 = WeatherAlert.objects.create(
            alert_type='rainstorm',
            alert_level='yellow',
            alert_name='预警1',
            alert_description='描述1',
            alert_time=self.now,
            location='地点1',
            longitude=116.0,
            latitude=39.0,
            publisher='单位1'
        )
        alert2 = WeatherAlert.objects.create(
            alert_type='typhoon',
            alert_level='red',
            alert_name='预警2',
            alert_description='描述2',
            alert_time=self.now,
            location='地点2',
            longitude=121.0,
            latitude=31.0,
            publisher='单位2'
        )
        self.assertNotEqual(alert1.alert_type, alert2.alert_type)
        self.assertNotEqual(alert1.alert_level, alert2.alert_level)
        self.assertNotEqual(alert1.location, alert2.location)
    
    def test_update_one_alert_not_affect_others(self):
        """测试更新一个预警不影响其他预警"""
        alert1 = WeatherAlert.objects.create(
            alert_type='rainstorm',
            alert_level='yellow',
            alert_name='预警1',
            alert_description='描述1',
            alert_time=self.now,
            location='地点1',
            longitude=116.0,
            latitude=39.0,
            publisher='单位1'
        )
        alert2 = WeatherAlert.objects.create(
            alert_type='typhoon',
            alert_level='red',
            alert_name='预警2',
            alert_description='描述2',
            alert_time=self.now,
            location='地点2',
            longitude=121.0,
            latitude=31.0,
            publisher='单位2'
        )
        update_data = {
            'alert_type': 'high_temp',
            'alert_level': 'orange',
            'alert_name': '更新后的预警',
            'alert_description': '更新后的描述',
            'alert_time': self.now.isoformat(),
            'location': '更新后的地点',
            'longitude': 120.0,
            'latitude': 30.0,
            'publisher': '更新后的单位'
        }
        self.client.put(f'/api/alerts/{alert1.id}/', update_data, format='json')
        alert2.refresh_from_db()
        self.assertEqual(alert2.alert_type, 'typhoon')
        self.assertEqual(alert2.alert_level, 'red')
        self.assertEqual(alert2.alert_name, '预警2')
    
    def test_delete_one_alert_not_affect_others(self):
        """测试删除一个预警不影响其他预警"""
        alert1 = WeatherAlert.objects.create(
            alert_type='rainstorm',
            alert_level='yellow',
            alert_name='预警1',
            alert_description='描述1',
            alert_time=self.now,
            location='地点1',
            longitude=116.0,
            latitude=39.0,
            publisher='单位1'
        )
        alert2 = WeatherAlert.objects.create(
            alert_type='typhoon',
            alert_level='red',
            alert_name='预警2',
            alert_description='描述2',
            alert_time=self.now,
            location='地点2',
            longitude=121.0,
            latitude=31.0,
            publisher='单位2'
        )
        self.client.delete(f'/api/alerts/{alert1.id}/')
        self.assertEqual(WeatherAlert.objects.count(), 1)
        self.assertTrue(WeatherAlert.objects.filter(id=alert2.id).exists())
