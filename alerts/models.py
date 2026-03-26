from django.db import models


class WeatherAlert(models.Model):
    """气象预警数据模型"""
    
    ALERT_LEVEL_CHOICES = [
        ('red', '红色预警'),
        ('orange', '橙色预警'),
        ('yellow', '黄色预警'),
        ('blue', '蓝色预警'),
    ]
    
    ALERT_TYPE_CHOICES = [
        ('typhoon', '台风'),
        ('rainstorm', '暴雨'),
        ('snowstorm', '暴雪'),
        ('cold_wave', '寒潮'),
        ('gale', '大风'),
        ('sandstorm', '沙尘暴'),
        ('high_temp', '高温'),
        ('drought', '干旱'),
        ('thunder', '雷电'),
        ('hail', '冰雹'),
        ('frost', '霜冻'),
        ('fog', '大雾'),
        ('haze', '霾'),
        ('road_icing', '道路结冰'),
        ('other', '其他'),
    ]
    
    alert_type = models.CharField(
        max_length=20,
        choices=ALERT_TYPE_CHOICES,
        verbose_name='预警类型'
    )
    alert_level = models.CharField(
        max_length=10,
        choices=ALERT_LEVEL_CHOICES,
        verbose_name='预警等级'
    )
    alert_name = models.CharField(max_length=100, verbose_name='预警名称')
    alert_description = models.TextField(verbose_name='预警描述')
    alert_time = models.DateTimeField(verbose_name='预警时间')
    location = models.CharField(max_length=200, verbose_name='预警地点')
    longitude = models.FloatField(verbose_name='经度')
    latitude = models.FloatField(verbose_name='纬度')
    publisher = models.CharField(max_length=100, verbose_name='发布单位')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='创建时间')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='更新时间')
    
    class Meta:
        verbose_name = '气象预警'
        verbose_name_plural = '气象预警'
        ordering = ['-alert_time']
    
    def __str__(self):
        return f"{self.location} - {self.alert_name}"
    
    def get_level_color(self):
        """获取预警等级对应的颜色"""
        color_map = {
            'red': '#ff0000',
            'orange': '#ff8800',
            'yellow': '#ffcc00',
            'blue': '#0088ff',
        }
        return color_map.get(self.alert_level, '#999999')
