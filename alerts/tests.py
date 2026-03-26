"""
气象预警API自动化测试模块
覆盖范围：模型测试、序列化器测试、API接口测试（正常/异常/边界场景）
使用Django自带测试框架，自动使用临时数据库，测试数据相互隔离
"""
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone
from rest_framework import status
from rest_framework.test import APIClient
from datetime import timedelta
from .models import WeatherAlert
from .serializers import WeatherAlertSerializer


class WeatherAlertModelTests(TestCase):
    """气象预警模型测试用例"""
    
    def setUp(self):
        """测试初始化：每个测试方法前都会执行，创建测试数据"""
        self.alert_data = {
            'alert_type': 'typhoon',
            'alert_level': 'red',
            'alert_name': '台风红色预警',
            'alert_description': '预计未来24小时将有强台风登陆',
            'alert_time': timezone.now(),
            'location': '广东省深圳市',
            'longitude': 114.06,
            'latitude': 22.54,
            'publisher': '深圳市气象局'
        }
    
    def test_create_alert_success(self):
        """测试：成功创建气象预警记录"""
        alert = WeatherAlert.objects.create(**self.alert_data)
        self.assertIsInstance(alert, WeatherAlert)
        self.assertEqual(alert.alert_type, 'typhoon')
        self.assertEqual(alert.get_alert_level_display(), '红色预警')
    
    def test_alert_str_method(self):
        """测试：模型的__str__方法返回正确格式"""
        alert = WeatherAlert.objects.create(**self.alert_data)
        expected_str = f"{alert.location} - {alert.alert_name}"
        self.assertEqual(str(alert), expected_str)
    
    def test_get_level_color_valid(self):
        """测试：获取有效的预警等级颜色"""
        alert = WeatherAlert.objects.create(**self.alert_data)
        self.assertEqual(alert.get_level_color(), '#ff0000')  # red
    
    def test_get_level_color_invalid(self):
        """测试：获取无效预警等级的默认颜色"""
        self.alert_data['alert_level'] = 'invalid'
        alert = WeatherAlert.objects.create(**self.alert_data)
        self.assertEqual(alert.get_level_color(), '#999999')
    
    def test_alert_ordering(self):
        """测试：预警按时间倒序排列"""
        alert_data1 = self.alert_data.copy()
        alert_data1['alert_time'] = timezone.now() - timedelta(hours=2)
        alert1 = WeatherAlert.objects.create(**alert_data1)
        
        alert_data2 = self.alert_data.copy()
        alert_data2['alert_time'] = timezone.now()
        alert_data2['location'] = '广州市'
        alert2 = WeatherAlert.objects.create(**alert_data2)
        
        alerts = WeatherAlert.objects.all()
        self.assertEqual(alerts.first(), alert2)


class WeatherAlertSerializerTests(TestCase):
    """气象预警序列化器测试用例"""
    
    def setUp(self):
        self.valid_data = {
            'alert_type': 'rainstorm',
            'alert_level': 'orange',
            'alert_name': '暴雨橙色预警',
            'alert_description': '预计未来6小时降雨量将达100毫米以上',
            'alert_time': timezone.now(),
            'location': '北京市朝阳区',
            'longitude': 116.48,
            'latitude': 39.92,
            'publisher': '北京市气象局'
        }
    
    def test_serializer_valid_data(self):
        """测试：有效数据通过序列化器验证"""
        serializer = WeatherAlertSerializer(data=self.valid_data)
        self.assertTrue(serializer.is_valid())
    
    def test_serializer_missing_required_field(self):
        """测试：缺少必填字段时序列化器验证失败"""
        invalid_data = self.valid_data.copy()
        del invalid_data['alert_type']
        serializer = WeatherAlertSerializer(data=invalid_data)
        self.assertFalse(serializer.is_valid())
        self.assertIn('alert_type', serializer.errors)
    
    def test_serializer_invalid_alert_type(self):
        """测试：无效的预警类型验证失败"""
        invalid_data = self.valid_data.copy()
        invalid_data['alert_type'] = 'invalid_type'
        serializer = WeatherAlertSerializer(data=invalid_data)
        self.assertFalse(serializer.is_valid())
    
    def test_serializer_invalid_alert_level(self):
        """测试：无效的预警等级验证失败"""
        invalid_data = self.valid_data.copy()
        invalid_data['alert_level'] = 'purple'
        serializer = WeatherAlertSerializer(data=invalid_data)
        self.assertFalse(serializer.is_valid())
    
    def test_serializer_read_only_fields(self):
        """测试：只读字段不可修改"""
        alert = WeatherAlert.objects.create(**self.valid_data)
        update_data = {
            'created_at': timezone.now() + timedelta(days=1),
            'alert_name': '更新的预警名称'
        }
        serializer = WeatherAlertSerializer(alert, data=update_data, partial=True)
        self.assertTrue(serializer.is_valid())
        updated_alert = serializer.save()
        self.assertEqual(updated_alert.alert_name, '更新的预警名称')
        self.assertNotEqual(updated_alert.created_at, update_data['created_at'])
    
    def test_serializer_output_contains_display_fields(self):
        """测试：序列化输出包含额外的显示字段"""
        alert = WeatherAlert.objects.create(**self.valid_data)
        serializer = WeatherAlertSerializer(alert)
        self.assertIn('level_display', serializer.data)
        self.assertIn('type_display', serializer.data)
        self.assertIn('level_color', serializer.data)


class WeatherAlertAPITests(TestCase):
    """气象预警API接口测试用例"""
    
    def setUp(self):
        """API测试初始化：创建APIClient和基础测试数据"""
        self.client = APIClient()
        self.base_url = reverse('weatheralert-list')  # 使用router生成的URL名称
        self.alert_data = {
            'alert_type': 'typhoon',
            'alert_level': 'red',
            'alert_name': '台风红色预警',
            'alert_description': '预计未来24小时将有强台风登陆',
            'alert_time': timezone.now().isoformat(),
            'location': '广东省深圳市',
            'longitude': 114.06,
            'latitude': 22.54,
            'publisher': '深圳市气象局'
        }
    
    def create_test_alert(self, **kwargs):
        """辅助方法：创建测试预警数据"""
        data = self.alert_data.copy()
        # 转换alert_time格式
        if isinstance(data['alert_time'], str):
            from datetime import datetime
            data['alert_time'] = datetime.fromisoformat(data['alert_time'].replace('Z', '+00:00'))
        data.update(kwargs)
        # 确保alert_time是datetime对象
        if 'alert_time' in data and isinstance(data['alert_time'], str):
            from datetime import datetime
            data['alert_time'] = datetime.fromisoformat(data['alert_time'].replace('Z', '+00:00'))
        return WeatherAlert.objects.create(**data)
    
    # ==================== 正常场景测试 ====================
    
    def test_list_alerts_success(self):
        """测试：获取预警列表成功"""
        self.create_test_alert()
        self.create_test_alert(location='广州市')
        response = self.client.get(self.base_url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 2)
    
    def test_create_alert_success(self):
        """测试：创建预警成功"""
        response = self.client.post(self.base_url, self.alert_data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(WeatherAlert.objects.count(), 1)
    
    def test_retrieve_alert_success(self):
        """测试：获取单个预警详情成功"""
        alert = self.create_test_alert()
        url = reverse('weatheralert-detail', args=[alert.id])
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['id'], alert.id)
    
    def test_update_alert_success(self):
        """测试：更新预警成功"""
        alert = self.create_test_alert()
        url = reverse('weatheralert-detail', args=[alert.id])
        update_data = self.alert_data.copy()
        update_data['alert_description'] = '更新后的预警描述'
        response = self.client.put(url, update_data, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        alert.refresh_from_db()
        self.assertEqual(alert.alert_description, '更新后的预警描述')
    
    def test_partial_update_alert_success(self):
        """测试：部分更新预警成功"""
        alert = self.create_test_alert()
        url = reverse('weatheralert-detail', args=[alert.id])
        response = self.client.patch(url, {'alert_level': 'orange'}, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        alert.refresh_from_db()
        self.assertEqual(alert.alert_level, 'orange')
    
    def test_delete_alert_success(self):
        """测试：删除预警成功"""
        alert = self.create_test_alert()
        url = reverse('weatheralert-detail', args=[alert.id])
        response = self.client.delete(url)
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
        self.assertEqual(WeatherAlert.objects.count(), 0)
    
    def test_get_today_alerts_success(self):
        """测试：获取当天预警列表成功"""
        self.create_test_alert(alert_time=timezone.now())
        self.create_test_alert(
            alert_time=timezone.now() - timedelta(days=2),
            location='两天前的预警'
        )
        url = reverse('weatheralert-today')
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)
    
    def test_get_recent_alerts_success(self):
        """测试：获取最近7天预警列表成功"""
        self.create_test_alert(alert_time=timezone.now())
        self.create_test_alert(
            alert_time=timezone.now() - timedelta(days=3),
            location='3天前的预警'
        )
        self.create_test_alert(
            alert_time=timezone.now() - timedelta(days=10),
            location='10天前的预警'
        )
        url = reverse('weatheralert-recent')
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 2)
    
    # ==================== 异常场景测试 ====================
    
    def test_create_alert_missing_fields(self):
        """测试：缺少必填字段时创建预警失败"""
        invalid_data = self.alert_data.copy()
        del invalid_data['alert_type']
        response = self.client.post(self.base_url, invalid_data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
    
    def test_create_alert_invalid_type(self):
        """测试：使用无效预警类型创建失败"""
        invalid_data = self.alert_data.copy()
        invalid_data['alert_type'] = 'invalid'
        response = self.client.post(self.base_url, invalid_data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
    
    def test_retrieve_nonexistent_alert(self):
        """测试：获取不存在的预警返回404"""
        url = reverse('weatheralert-detail', args=[9999])
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)
    
    def test_update_nonexistent_alert(self):
        """测试：更新不存在的预警返回404"""
        url = reverse('weatheralert-detail', args=[9999])
        response = self.client.put(url, self.alert_data, format='json')
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)
    
    def test_delete_nonexistent_alert(self):
        """测试：删除不存在的预警返回404"""
        url = reverse('weatheralert-detail', args=[9999])
        response = self.client.delete(url)
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)
    
    def test_update_alert_invalid_data(self):
        """测试：使用无效数据更新预警失败"""
        alert = self.create_test_alert()
        url = reverse('weatheralert-detail', args=[alert.id])
        invalid_data = {'alert_level': 'purple'}  # 无效的预警等级
        response = self.client.patch(url, invalid_data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
    
    def test_alert_with_invalid_coordinates(self):
        """测试：使用无效的坐标数据创建预警"""
        invalid_data = self.alert_data.copy()
        invalid_data['longitude'] = 200.0  # 经度超出有效范围[-180, 180]
        response = self.client.post(self.base_url, invalid_data, format='json')
        # 注意：当前模型没有坐标验证，这个测试预期通过
        # 实际项目中应该添加坐标验证，那时应该返回400
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
    
    # ==================== 边界场景测试 ====================
    
    def test_empty_alert_list(self):
        """测试：空预警列表返回200和空数组"""
        response = self.client.get(self.base_url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 0)
    
    def test_pagination_boundary(self):
        """测试：分页边界场景（创建多个预警测试分页）"""
        for i in range(15):  # 创建15条测试数据
            self.create_test_alert(location=f'测试地点{i}')
        response = self.client.get(self.base_url, {'limit': 10})
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        # 注意：需要在settings中配置分页才会生效
    
    def test_max_length_boundary(self):
        """测试：字段最大长度边界"""
        boundary_data = self.alert_data.copy()
        boundary_data['alert_name'] = 'A' * 100  # 最大长度边界
        response = self.client.post(self.base_url, boundary_data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
    
    def test_exceed_max_length(self):
        """测试：超出字段最大长度"""
        invalid_data = self.alert_data.copy()
        invalid_data['alert_name'] = 'A' * 101  # 超出最大长度
        response = self.client.post(self.base_url, invalid_data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
    
    def test_future_alert_time(self):
        """测试：预警时间为未来时间"""
        future_data = self.alert_data.copy()
        future_data['alert_time'] = (timezone.now() + timedelta(days=1)).isoformat()
        response = self.client.post(self.base_url, future_data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
    
    def test_past_alert_time(self):
        """测试：预警时间为很早的过去时间"""
        past_data = self.alert_data.copy()
        past_data['alert_time'] = (timezone.now() - timedelta(days=365 * 10)).isoformat()  # 10年前
        response = self.client.post(self.base_url, past_data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
    
    def test_today_alerts_boundary(self):
        """测试：当天预警的时间边界"""
        # 创建今天零点零分的预警
        today_start = timezone.make_aware(
            timezone.datetime.combine(timezone.now().date(), timezone.datetime.min.time())
        )
        self.create_test_alert(alert_time=today_start)
        
        # 创建昨天23:59:59的预警
        yesterday_end = today_start - timedelta(seconds=1)
        self.create_test_alert(alert_time=yesterday_end, location='昨天的预警')
        
        url = reverse('weatheralert-today')
        response = self.client.get(url)
        self.assertEqual(len(response.data), 1)
    
    def test_recent_alerts_boundary(self):
        """测试：最近7天预警的时间边界"""
        # 接近7天前的预警（应该包含，使用6.9天前）
        nearly_seven_days_ago = timezone.now() - timedelta(days=6, hours=23)
        self.create_test_alert(alert_time=nearly_seven_days_ago)
        
        # 8天前的预警（不应该包含）
        eight_days_ago = timezone.now() - timedelta(days=8)
        self.create_test_alert(alert_time=eight_days_ago, location='8天前的预警')
        
        url = reverse('weatheralert-recent')
        response = self.client.get(url)
        self.assertEqual(len(response.data), 1)
    
    def test_special_characters_in_text_fields(self):
        """测试：文本字段包含特殊字符"""
        special_data = self.alert_data.copy()
        special_data['alert_name'] = '预警!@#$%^&*()_+特殊字符测试'
        special_data['alert_description'] = '描述包含\n换行\t制表符和"引号"'
        response = self.client.post(self.base_url, special_data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data['alert_name'], '预警!@#$%^&*()_+特殊字符测试')
    
    def test_large_text_description(self):
        """测试：大量文本数据作为预警描述"""
        large_data = self.alert_data.copy()
        large_data['alert_description'] = '长文本测试' * 1000  # 大量文字
        response = self.client.post(self.base_url, large_data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
    
    def test_concurrent_operations_isolation(self):
        """测试：并发操作的数据隔离（通过多次创建删除验证）"""
        # 第一次操作
        alert1 = self.create_test_alert(location='地点A')
        self.assertEqual(WeatherAlert.objects.count(), 1)
        
        # 删除后
        alert1.delete()
        self.assertEqual(WeatherAlert.objects.count(), 0)
        
        # 第二次操作（验证前一个测试的数据不会残留）
        alert2 = self.create_test_alert(location='地点B')
        self.assertEqual(WeatherAlert.objects.count(), 1)
        self.assertEqual(alert2.location, '地点B')


class WeatherAlertEdgeCaseTests(TestCase):
    """额外的边界场景测试"""
    
    def setUp(self):
        self.client = APIClient()
        self.alert_data = {
            'alert_type': 'typhoon',
            'alert_level': 'red',
            'alert_name': '台风红色预警',
            'alert_description': '测试描述',
            'alert_time': timezone.now().isoformat(),
            'location': '广东省深圳市',
            'longitude': 114.06,
            'latitude': 22.54,
            'publisher': '深圳市气象局'
        }
    
    def test_all_alert_types(self):
        """测试：遍历所有有效的预警类型"""
        valid_types = [
            'typhoon', 'rainstorm', 'snowstorm', 'cold_wave', 'gale',
            'sandstorm', 'high_temp', 'drought', 'thunder', 'hail',
            'frost', 'fog', 'haze', 'road_icing', 'other'
        ]
        for alert_type in valid_types:
            data = self.alert_data.copy()
            data['alert_type'] = alert_type
            response = self.client.post(reverse('weatheralert-list'), data, format='json')
            self.assertEqual(response.status_code, status.HTTP_201_CREATED, 
                             f"Failed for alert_type: {alert_type}")
    
    def test_all_alert_levels(self):
        """测试：遍历所有有效的预警等级"""
        valid_levels = ['red', 'orange', 'yellow', 'blue']
        for level in valid_levels:
            data = self.alert_data.copy()
            data['alert_level'] = level
            response = self.client.post(reverse('weatheralert-list'), data, format='json')
            self.assertEqual(response.status_code, status.HTTP_201_CREATED,
                             f"Failed for alert_level: {level}")
    
    def test_extreme_coordinates(self):
        """测试：极端坐标值"""
        extreme_coords = [
            (180.0, 90.0),    # 最大经纬度
            (-180.0, -90.0),  # 最小经纬度
            (0.0, 0.0),       # 零坐标
            (0.123456, 0.123456),  # 高精度坐标
        ]
        for lon, lat in extreme_coords:
            data = self.alert_data.copy()
            data['longitude'] = lon
            data['latitude'] = lat
            response = self.client.post(reverse('weatheralert-list'), data, format='json')
            self.assertEqual(response.status_code, status.HTTP_201_CREATED,
                             f"Failed for coordinates: {lon}, {lat}")
    
    def test_empty_location_field(self):
        """测试：空位置字段"""
        data = self.alert_data.copy()
        data['location'] = ''
        response = self.client.post(reverse('weatheralert-list'), data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
    
    def test_duplicate_alerts(self):
        """测试：创建重复数据（相同内容但不同记录）"""
        response1 = self.client.post(reverse('weatheralert-list'), self.alert_data, format='json')
        self.assertEqual(response1.status_code, status.HTTP_201_CREATED)
        
        response2 = self.client.post(reverse('weatheralert-list'), self.alert_data, format='json')
        self.assertEqual(response2.status_code, status.HTTP_201_CREATED)
        
        self.assertEqual(WeatherAlert.objects.count(), 2)
