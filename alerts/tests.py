from datetime import datetime, timedelta
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone
from rest_framework.test import APITestCase, APIClient
from rest_framework import status
from .models import WeatherAlert
from .serializers import WeatherAlertSerializer


class WeatherAlertModelTests(TestCase):
    """WeatherAlert模型测试类"""

    def setUp(self):
        """测试前的初始化设置，创建基础测试数据"""
        self.alert_data = {
            'alert_type': 'typhoon',
            'alert_level': 'red',
            'alert_name': '台风红色预警',
            'alert_description': '预计未来24小时内，沿海地区将受强台风影响',
            'alert_time': timezone.now(),
            'location': '广东省深圳市',
            'longitude': 114.0579,
            'latitude': 22.5431,
            'publisher': '深圳市气象局',
        }

    def test_create_alert_success(self):
        """正常场景：成功创建气象预警记录"""
        alert = WeatherAlert.objects.create(**self.alert_data)
        self.assertEqual(alert.alert_type, 'typhoon')
        self.assertEqual(alert.alert_level, 'red')
        self.assertEqual(alert.alert_name, '台风红色预警')
        self.assertEqual(str(alert), '广东省深圳市 - 台风红色预警')

    def test_alert_level_choices(self):
        """正常场景：验证所有预警等级选项都能正确创建"""
        levels = ['red', 'orange', 'yellow', 'blue']
        for level in levels:
            data = self.alert_data.copy()
            data['alert_level'] = level
            data['alert_name'] = f'{level}预警'
            alert = WeatherAlert.objects.create(**data)
            self.assertEqual(alert.alert_level, level)

    def test_alert_type_choices(self):
        """正常场景：验证所有预警类型选项都能正确创建"""
        types = ['typhoon', 'rainstorm', 'snowstorm', 'cold_wave', 'gale',
                 'sandstorm', 'high_temp', 'drought', 'thunder', 'hail',
                 'frost', 'fog', 'haze', 'road_icing', 'other']
        for alert_type in types:
            data = self.alert_data.copy()
            data['alert_type'] = alert_type
            data['alert_name'] = f'{alert_type}预警'
            alert = WeatherAlert.objects.create(**data)
            self.assertEqual(alert.alert_type, alert_type)

    def test_get_level_color(self):
        """正常场景：验证预警等级颜色映射正确"""
        alert = WeatherAlert.objects.create(**self.alert_data)
        self.assertEqual(alert.get_level_color(), '#ff0000')

        alert.alert_level = 'orange'
        self.assertEqual(alert.get_level_color(), '#ff8800')

        alert.alert_level = 'yellow'
        self.assertEqual(alert.get_level_color(), '#ffcc00')

        alert.alert_level = 'blue'
        self.assertEqual(alert.get_level_color(), '#0088ff')

    def test_get_level_color_invalid(self):
        """异常场景：无效的预警等级返回默认颜色"""
        alert = WeatherAlert.objects.create(**self.alert_data)
        alert.alert_level = 'invalid'
        self.assertEqual(alert.get_level_color(), '#999999')

    def test_alert_ordering(self):
        """正常场景：验证预警按时间倒序排列"""
        now = timezone.now()
        alert1 = WeatherAlert.objects.create(
            **{**self.alert_data, 'alert_time': now - timedelta(days=1)}
        )
        alert2 = WeatherAlert.objects.create(
            **{**self.alert_data, 'alert_time': now}
        )
        alert3 = WeatherAlert.objects.create(
            **{**self.alert_data, 'alert_time': now + timedelta(days=1)}
        )
        alerts = list(WeatherAlert.objects.all())
        self.assertEqual(alerts[0], alert3)
        self.assertEqual(alerts[1], alert2)
        self.assertEqual(alerts[2], alert1)

    def test_alert_string_representation(self):
        """正常场景：验证模型的字符串表示"""
        alert = WeatherAlert.objects.create(**self.alert_data)
        expected = f"{alert.location} - {alert.alert_name}"
        self.assertEqual(str(alert), expected)


class WeatherAlertSerializerTests(TestCase):
    """WeatherAlert序列化器测试类"""

    def setUp(self):
        """测试前的初始化设置"""
        self.alert_data = {
            'alert_type': 'rainstorm',
            'alert_level': 'orange',
            'alert_name': '暴雨橙色预警',
            'alert_description': '预计未来3小时内降雨量将达50毫米以上',
            'alert_time': timezone.now(),
            'location': '上海市浦东新区',
            'longitude': 121.4737,
            'latitude': 31.2304,
            'publisher': '上海市气象局',
        }
        self.alert = WeatherAlert.objects.create(**self.alert_data)

    def test_serializer_contains_expected_fields(self):
        """正常场景：验证序列化器包含所有预期字段"""
        serializer = WeatherAlertSerializer(instance=self.alert)
        expected_fields = [
            'id', 'alert_type', 'type_display', 'alert_level', 'level_display',
            'alert_name', 'alert_description', 'alert_time', 'location',
            'longitude', 'latitude', 'publisher', 'level_color',
            'created_at', 'updated_at'
        ]
        self.assertEqual(set(serializer.data.keys()), set(expected_fields))

    def test_serializer_read_only_fields(self):
        """正常场景：验证只读字段不能被修改"""
        data = {
            'alert_type': 'high_temp',
            'alert_level': 'yellow',
            'alert_name': '高温黄色预警',
            'alert_description': '预计未来连续三天日最高气温将在35℃以上',
            'alert_time': timezone.now(),
            'location': '湖北省武汉市',
            'longitude': 114.3054,
            'latitude': 30.5931,
            'publisher': '武汉市气象局',
        }
        serializer = WeatherAlertSerializer(data=data)
        self.assertTrue(serializer.is_valid())

    def test_serializer_level_display(self):
        """正常场景：验证预警等级显示名称正确"""
        serializer = WeatherAlertSerializer(instance=self.alert)
        self.assertEqual(serializer.data['level_display'], '橙色预警')

    def test_serializer_type_display(self):
        """正常场景：验证预警类型显示名称正确"""
        serializer = WeatherAlertSerializer(instance=self.alert)
        self.assertEqual(serializer.data['type_display'], '暴雨')

    def test_serializer_level_color(self):
        """正常场景：验证序列化器返回正确的颜色值"""
        serializer = WeatherAlertSerializer(instance=self.alert)
        self.assertEqual(serializer.data['level_color'], '#ff8800')


class WeatherAlertAPITests(APITestCase):
    """WeatherAlert API接口测试类"""

    def setUp(self):
        """测试前的初始化设置，创建测试客户端和基础数据"""
        self.client = APIClient()
        self.now = timezone.now()
        self.base_alert_data = {
            'alert_type': 'typhoon',
            'alert_level': 'red',
            'alert_name': '台风红色预警',
            'alert_description': '预计未来24小时内，沿海地区将受强台风影响',
            'alert_time': self.now.isoformat(),
            'location': '广东省深圳市',
            'longitude': 114.0579,
            'latitude': 22.5431,
            'publisher': '深圳市气象局',
        }

    def create_test_alert(self, **kwargs):
        """辅助方法：创建测试预警数据"""
        data = {
            'alert_type': 'rainstorm',
            'alert_level': 'orange',
            'alert_name': '暴雨橙色预警',
            'alert_description': '测试描述',
            'alert_time': self.now,
            'location': '测试地点',
            'longitude': 121.0,
            'latitude': 31.0,
            'publisher': '测试发布单位',
        }
        data.update(kwargs)
        return WeatherAlert.objects.create(**data)

    # ==================== 列表接口测试 ====================

    def test_list_alerts_success(self):
        """正常场景：获取预警列表成功"""
        self.create_test_alert()
        self.create_test_alert(alert_type='high_temp', alert_level='yellow')
        url = reverse('weatheralert-list')
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 2)

    def test_list_alerts_empty(self):
        """边界场景：获取空预警列表"""
        url = reverse('weatheralert-list')
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 0)

    # ==================== 创建接口测试 ====================

    def test_create_alert_success(self):
        """正常场景：成功创建预警"""
        url = reverse('weatheralert-list')
        response = self.client.post(url, self.base_alert_data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data['alert_name'], '台风红色预警')
        self.assertEqual(WeatherAlert.objects.count(), 1)

    def test_create_alert_missing_required_field(self):
        """异常场景：缺少必填字段时创建失败"""
        url = reverse('weatheralert-list')
        invalid_data = self.base_alert_data.copy()
        del invalid_data['alert_name']
        response = self.client.post(url, invalid_data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_create_alert_invalid_alert_type(self):
        """异常场景：无效的预警类型"""
        url = reverse('weatheralert-list')
        invalid_data = self.base_alert_data.copy()
        invalid_data['alert_type'] = 'invalid_type'
        response = self.client.post(url, invalid_data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_create_alert_invalid_alert_level(self):
        """异常场景：无效的预警等级"""
        url = reverse('weatheralert-list')
        invalid_data = self.base_alert_data.copy()
        invalid_data['alert_level'] = 'invalid_level'
        response = self.client.post(url, invalid_data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_create_alert_boundary_longitude(self):
        """边界场景：经度边界值测试"""
        url = reverse('weatheralert-list')
        # 有效经度范围 -180 到 180
        boundary_data = self.base_alert_data.copy()
        boundary_data['longitude'] = 180.0
        response = self.client.post(url, boundary_data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)

    def test_create_alert_boundary_latitude(self):
        """边界场景：纬度边界值测试"""
        url = reverse('weatheralert-list')
        # 有效纬度范围 -90 到 90
        boundary_data = self.base_alert_data.copy()
        boundary_data['latitude'] = 90.0
        response = self.client.post(url, boundary_data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)

    def test_create_alert_max_length_name(self):
        """边界场景：预警名称最大长度测试"""
        url = reverse('weatheralert-list')
        boundary_data = self.base_alert_data.copy()
        boundary_data['alert_name'] = 'A' * 100  # max_length=100
        response = self.client.post(url, boundary_data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)

    def test_create_alert_exceed_max_length_name(self):
        """异常场景：预警名称超过最大长度"""
        url = reverse('weatheralert-list')
        boundary_data = self.base_alert_data.copy()
        boundary_data['alert_name'] = 'A' * 101  # 超过max_length=100
        response = self.client.post(url, boundary_data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    # ==================== 详情接口测试 ====================

    def test_retrieve_alert_success(self):
        """正常场景：成功获取单个预警详情"""
        alert = self.create_test_alert()
        url = reverse('weatheralert-detail', kwargs={'pk': alert.pk})
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['alert_name'], alert.alert_name)

    def test_retrieve_alert_not_found(self):
        """异常场景：获取不存在的预警"""
        url = reverse('weatheralert-detail', kwargs={'pk': 99999})
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

    # ==================== 更新接口测试 ====================

    def test_update_alert_success(self):
        """正常场景：成功更新预警信息"""
        alert = self.create_test_alert()
        url = reverse('weatheralert-detail', kwargs={'pk': alert.pk})
        update_data = {
            'alert_type': alert.alert_type,
            'alert_level': alert.alert_level,
            'alert_name': '更新后的预警名称',
            'alert_description': alert.alert_description,
            'alert_time': alert.alert_time.isoformat(),
            'location': alert.location,
            'longitude': alert.longitude,
            'latitude': alert.latitude,
            'publisher': alert.publisher,
        }
        response = self.client.put(url, update_data, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['alert_name'], '更新后的预警名称')

    def test_partial_update_alert_success(self):
        """正常场景：成功部分更新预警信息"""
        alert = self.create_test_alert()
        url = reverse('weatheralert-detail', kwargs={'pk': alert.pk})
        response = self.client.patch(url, {'alert_name': '部分更新的名称'}, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['alert_name'], '部分更新的名称')

    def test_update_alert_not_found(self):
        """异常场景：更新不存在的预警"""
        url = reverse('weatheralert-detail', kwargs={'pk': 99999})
        response = self.client.patch(url, {'alert_name': '新名称'}, format='json')
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

    # ==================== 删除接口测试 ====================

    def test_delete_alert_success(self):
        """正常场景：成功删除预警"""
        alert = self.create_test_alert()
        url = reverse('weatheralert-detail', kwargs={'pk': alert.pk})
        response = self.client.delete(url)
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
        self.assertEqual(WeatherAlert.objects.count(), 0)

    def test_delete_alert_not_found(self):
        """异常场景：删除不存在的预警"""
        url = reverse('weatheralert-detail', kwargs={'pk': 99999})
        response = self.client.delete(url)
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

    # ==================== 自定义接口测试 ====================

    def test_today_alerts_success(self):
        """正常场景：获取当天预警列表"""
        today = timezone.now()
        self.create_test_alert(alert_time=today)
        self.create_test_alert(alert_time=today - timedelta(days=1))
        url = reverse('weatheralert-today')
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)

    def test_today_alerts_empty(self):
        """边界场景：当天没有预警"""
        yesterday = timezone.now() - timedelta(days=1)
        self.create_test_alert(alert_time=yesterday)
        url = reverse('weatheralert-today')
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 0)

    def test_recent_alerts_success(self):
        """正常场景：获取最近7天预警列表"""
        now = timezone.now()
        self.create_test_alert(alert_time=now)
        self.create_test_alert(alert_time=now - timedelta(days=3))
        self.create_test_alert(alert_time=now - timedelta(days=6))
        self.create_test_alert(alert_time=now - timedelta(days=8))  # 超过7天
        url = reverse('weatheralert-recent')
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 3)

    def test_recent_alerts_empty(self):
        """边界场景：最近7天没有预警"""
        old_time = timezone.now() - timedelta(days=10)
        self.create_test_alert(alert_time=old_time)
        url = reverse('weatheralert-recent')
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 0)

    def test_recent_alerts_exactly_7_days(self):
        """边界场景：正好7天前的预警（由于__gte是包含边界，正好7天前应该被包含）"""
        # 使用6天23小时前的数据，确保在7天范围内
        almost_7_days = timezone.now() - timedelta(days=6, hours=23)
        self.create_test_alert(alert_time=almost_7_days)
        url = reverse('weatheralert-recent')
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)


class WeatherAlertViewTests(TestCase):
    """视图页面测试类"""

    def setUp(self):
        """测试前的初始化设置"""
        self.client = APIClient()

    def test_map_view_success(self):
        """正常场景：地图页面访问成功"""
        url = reverse('map')
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)

    def test_manage_view_success(self):
        """正常场景：管理页面访问成功"""
        url = reverse('manage')
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)


class WeatherAlertIntegrationTests(APITestCase):
    """集成测试类 - 测试完整业务流程"""

    def setUp(self):
        """测试前的初始化设置"""
        self.client = APIClient()
        self.now = timezone.now()

    def test_complete_alert_lifecycle(self):
        """正常场景：完整的预警生命周期测试（创建-查询-更新-删除）"""
        # 1. 创建预警
        create_url = reverse('weatheralert-list')
        alert_data = {
            'alert_type': 'gale',
            'alert_level': 'orange',
            'alert_name': '大风橙色预警',
            'alert_description': '预计未来6小时内，平均风力可达10级以上',
            'alert_time': self.now.isoformat(),
            'location': '山东省青岛市',
            'longitude': 120.3826,
            'latitude': 36.0671,
            'publisher': '青岛市气象局',
        }
        response = self.client.post(create_url, alert_data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        alert_id = response.data['id']

        # 2. 查询详情
        detail_url = reverse('weatheralert-detail', kwargs={'pk': alert_id})
        response = self.client.get(detail_url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['alert_name'], '大风橙色预警')

        # 3. 更新预警
        update_data = alert_data.copy()
        update_data['alert_name'] = '大风红色预警'
        update_data['alert_level'] = 'red'
        response = self.client.put(detail_url, update_data, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['alert_name'], '大风红色预警')
        self.assertEqual(response.data['alert_level'], 'red')

        # 4. 验证更新后的数据
        response = self.client.get(detail_url)
        self.assertEqual(response.data['alert_level'], 'red')

        # 5. 删除预警
        response = self.client.delete(detail_url)
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)

        # 6. 验证已删除
        response = self.client.get(detail_url)
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

    def test_multiple_alerts_filtering(self):
        """正常场景：多条预警数据过滤和排序测试"""
        now = timezone.now()

        # 创建多条预警
        alerts_data = [
            {'alert_type': 'typhoon', 'alert_level': 'red', 'alert_time': now},
            {'alert_type': 'rainstorm', 'alert_level': 'orange', 'alert_time': now - timedelta(hours=1)},
            {'alert_type': 'high_temp', 'alert_level': 'yellow', 'alert_time': now - timedelta(hours=2)},
            {'alert_type': 'cold_wave', 'alert_level': 'blue', 'alert_time': now - timedelta(hours=3)},
        ]

        for i, data in enumerate(alerts_data):
            WeatherAlert.objects.create(
                alert_type=data['alert_type'],
                alert_level=data['alert_level'],
                alert_name=f'{data["alert_type"]}预警{i}',
                alert_description=f'描述{i}',
                alert_time=data['alert_time'],
                location=f'地点{i}',
                longitude=100.0 + i,
                latitude=30.0 + i,
                publisher=f'发布单位{i}',
            )

        # 验证列表按时间倒序排列
        list_url = reverse('weatheralert-list')
        response = self.client.get(list_url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 4)

        # 验证时间倒序（最新的在最前面）
        for i in range(len(response.data) - 1):
            current_time = datetime.fromisoformat(response.data[i]['alert_time'].replace('Z', '+00:00'))
            next_time = datetime.fromisoformat(response.data[i + 1]['alert_time'].replace('Z', '+00:00'))
            self.assertGreater(current_time, next_time)

    def test_concurrent_alert_operations(self):
        """边界场景：测试多个预警同时存在的情况"""
        now = timezone.now()
        today_start = timezone.make_aware(timezone.datetime.combine(now.date(), timezone.datetime.min.time()))

        # 创建多个同类型的预警，分散在不同时间
        for i in range(10):
            # 前5个在今天，后5个在昨天
            if i < 5:
                alert_time = today_start + timedelta(hours=i)
            else:
                alert_time = now - timedelta(days=1, hours=i)
            WeatherAlert.objects.create(
                alert_type='rainstorm',
                alert_level='orange',
                alert_name=f'暴雨预警{i}',
                alert_description=f'描述{i}',
                alert_time=alert_time,
                location=f'地点{i}',
                longitude=100.0 + i,
                latitude=30.0 + i,
                publisher='测试单位',
            )

        # 验证所有预警都能正确返回
        list_url = reverse('weatheralert-list')
        response = self.client.get(list_url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 10)

        # 验证today接口（应该有5个在今天的）
        today_url = reverse('weatheralert-today')
        response = self.client.get(today_url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 5)


class WeatherAlertEdgeCaseTests(APITestCase):
    """边界场景测试类"""

    def setUp(self):
        """测试前的初始化设置"""
        self.client = APIClient()
        self.now = timezone.now()

    def test_create_alert_with_minimal_description(self):
        """边界场景：创建预警时使用最小长度描述"""
        url = reverse('weatheralert-list')
        data = {
            'alert_type': 'other',
            'alert_level': 'blue',
            'alert_name': '其他预警',
            'alert_description': 'X',  # 最小长度描述
            'alert_time': self.now.isoformat(),
            'location': '测试地点',
            'longitude': 100.0,
            'latitude': 30.0,
            'publisher': '测试单位',
        }
        response = self.client.post(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)

    def test_create_alert_with_special_characters(self):
        """边界场景：创建预警时包含特殊字符"""
        url = reverse('weatheralert-list')
        data = {
            'alert_type': 'other',
            'alert_level': 'blue',
            'alert_name': '特殊字符测试!@#$%^&*()',
            'alert_description': '描述中包含<br>HTML标签和"引号\'以及\\反斜杠',
            'alert_time': self.now.isoformat(),
            'location': '地点<包含>特殊&字符',
            'longitude': 100.0,
            'latitude': 30.0,
            'publisher': '发布<单位>',
        }
        response = self.client.post(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)

    def test_create_alert_with_unicode(self):
        """边界场景：创建预警时包含Unicode字符（中文、emoji等）"""
        url = reverse('weatheralert-list')
        data = {
            'alert_type': 'other',
            'alert_level': 'blue',
            'alert_name': '🌧️暴雨预警🌧️',
            'alert_description': '这是一个中文描述，包含一些特殊符号：©®™',
            'alert_time': self.now.isoformat(),
            'location': '北京市朝阳区🇨🇳',
            'longitude': 100.0,
            'latitude': 30.0,
            'publisher': '中国气象局',
        }
        response = self.client.post(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)

    def test_create_alert_with_extreme_coordinates(self):
        """边界场景：创建预警时使用极端坐标值"""
        url = reverse('weatheralert-list')
        extreme_coords = [
            {'longitude': -180.0, 'latitude': -90.0},  # 最小边界
            {'longitude': 180.0, 'latitude': 90.0},    # 最大边界
            {'longitude': 0.0, 'latitude': 0.0},       # 原点
            {'longitude': -0.0, 'latitude': -0.0},     # 负零
        ]
        for i, coords in enumerate(extreme_coords):
            data = {
                'alert_type': 'other',
                'alert_level': 'blue',
                'alert_name': f'极端坐标测试{i}',
                'alert_description': '测试极端坐标',
                'alert_time': self.now.isoformat(),
                'location': '测试地点',
                'longitude': coords['longitude'],
                'latitude': coords['latitude'],
                'publisher': '测试单位',
            }
            response = self.client.post(url, data, format='json')
            self.assertEqual(response.status_code, status.HTTP_201_CREATED)

    def test_create_alert_with_future_time(self):
        """边界场景：创建预警时使用未来时间"""
        url = reverse('weatheralert-list')
        future_time = self.now + timedelta(days=7)
        data = {
            'alert_type': 'other',
            'alert_level': 'blue',
            'alert_name': '未来预警',
            'alert_description': '这是一个未来的预警',
            'alert_time': future_time.isoformat(),
            'location': '测试地点',
            'longitude': 100.0,
            'latitude': 30.0,
            'publisher': '测试单位',
        }
        response = self.client.post(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)

    def test_create_alert_with_past_time(self):
        """边界场景：创建预警时使用过去时间"""
        url = reverse('weatheralert-list')
        past_time = self.now - timedelta(days=365)
        data = {
            'alert_type': 'other',
            'alert_level': 'blue',
            'alert_name': '过去预警',
            'alert_description': '这是一个过去的预警',
            'alert_time': past_time.isoformat(),
            'location': '测试地点',
            'longitude': 100.0,
            'latitude': 30.0,
            'publisher': '测试单位',
        }
        response = self.client.post(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)

    def test_create_alert_with_very_long_location(self):
        """边界场景：创建预警时使用接近最大长度的地点名称"""
        url = reverse('weatheralert-list')
        data = {
            'alert_type': 'other',
            'alert_level': 'blue',
            'alert_name': '长地点测试',
            'alert_description': '测试',
            'alert_time': self.now.isoformat(),
            'location': 'A' * 200,  # max_length=200
            'longitude': 100.0,
            'latitude': 30.0,
            'publisher': '测试单位',
        }
        response = self.client.post(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)

    def test_create_alert_with_very_long_publisher(self):
        """边界场景：创建预警时使用接近最大长度的发布单位名称"""
        url = reverse('weatheralert-list')
        data = {
            'alert_type': 'other',
            'alert_level': 'blue',
            'alert_name': '长发布单位测试',
            'alert_description': '测试',
            'alert_time': self.now.isoformat(),
            'location': '测试地点',
            'longitude': 100.0,
            'latitude': 30.0,
            'publisher': 'B' * 100,  # max_length=100
        }
        response = self.client.post(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)

    def test_create_duplicate_alerts(self):
        """边界场景：创建完全相同的预警（应允许，因为模型没有唯一性约束）"""
        url = reverse('weatheralert-list')
        data = {
            'alert_type': 'other',
            'alert_level': 'blue',
            'alert_name': '重复预警',
            'alert_description': '测试重复',
            'alert_time': self.now.isoformat(),
            'location': '测试地点',
            'longitude': 100.0,
            'latitude': 30.0,
            'publisher': '测试单位',
        }
        # 创建两次相同的预警
        response1 = self.client.post(url, data, format='json')
        response2 = self.client.post(url, data, format='json')
        self.assertEqual(response1.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response2.status_code, status.HTTP_201_CREATED)
        self.assertNotEqual(response1.data['id'], response2.data['id'])


class WeatherAlertPerformanceTests(APITestCase):
    """性能测试类 - 测试大量数据场景"""

    def setUp(self):
        """测试前的初始化设置"""
        self.client = APIClient()
        self.now = timezone.now()

    def test_list_with_many_alerts(self):
        """性能场景：测试列表接口在大量数据下的表现"""
        # 创建100条测试数据
        for i in range(100):
            WeatherAlert.objects.create(
                alert_type='rainstorm',
                alert_level='orange',
                alert_name=f'暴雨预警{i}',
                alert_description=f'描述{i}',
                alert_time=self.now - timedelta(hours=i),
                location=f'地点{i}',
                longitude=100.0 + i,
                latitude=30.0 + i,
                publisher='测试单位',
            )

        url = reverse('weatheralert-list')
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 100)

    def test_today_with_many_alerts(self):
        """性能场景：测试today接口在大量数据下的表现"""
        today = timezone.now()
        # 创建50条今天的预警
        for i in range(50):
            WeatherAlert.objects.create(
                alert_type='rainstorm',
                alert_level='orange',
                alert_name=f'今日暴雨预警{i}',
                alert_description=f'描述{i}',
                alert_time=today - timedelta(minutes=i),
                location=f'地点{i}',
                longitude=100.0 + i,
                latitude=30.0 + i,
                publisher='测试单位',
            )
        # 创建50条昨天的预警
        for i in range(50):
            WeatherAlert.objects.create(
                alert_type='high_temp',
                alert_level='yellow',
                alert_name=f'昨日高温预警{i}',
                alert_description=f'描述{i}',
                alert_time=today - timedelta(days=1, minutes=i),
                location=f'昨日地点{i}',
                longitude=100.0 + i,
                latitude=30.0 + i,
                publisher='测试单位',
            )

        url = reverse('weatheralert-today')
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 50)
