from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone as django_timezone


class UserProfile(models.Model):
    """用戶資料模型"""
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='profile', verbose_name='用戶')
    phone = models.CharField('電話號碼', max_length=20, blank=True)
    department = models.CharField('部門', max_length=100, blank=True)
    position = models.CharField('職位', max_length=100, blank=True)
    avatar = models.ImageField('頭像', upload_to='avatars/', blank=True, null=True)
    bio = models.TextField('個人簡介', blank=True)
    created_at = models.DateTimeField('建立時間', default=django_timezone.now)
    updated_at = models.DateTimeField('更新時間', auto_now=True)

    class Meta:
        verbose_name = '用戶資料'
        verbose_name_plural = '用戶資料'

    def __str__(self):
        return f'{self.user.username} 的資料'

    def get_full_name(self):
        """獲取完整姓名"""
        if self.user.first_name and self.user.last_name:
            return f'{self.user.last_name}{self.user.first_name}'
        return self.user.username


class UserPreference(models.Model):
    """用戶偏好設定模型"""
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='preferences', verbose_name='用戶')
    favorite_stores = models.ManyToManyField('stores.Store', blank=True, verbose_name='收藏餐廳')
    notification_email = models.BooleanField('電子郵件通知', default=True)
    notification_sms = models.BooleanField('簡訊通知', default=False)
    language = models.CharField('語言', max_length=10, default='zh-hant', choices=[
        ('zh-hant', '繁體中文'),
        ('en', 'English'),
    ])
    timezone = models.CharField('時區', max_length=50, default='Asia/Taipei')
    created_at = models.DateTimeField('建立時間', default=django_timezone.now)
    updated_at = models.DateTimeField('更新時間', auto_now=True)

    class Meta:
        verbose_name = '用戶偏好'
        verbose_name_plural = '用戶偏好'

    def __str__(self):
        return f'{self.user.username} 的偏好設定'
