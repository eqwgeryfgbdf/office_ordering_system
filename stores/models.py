from django.db import models
from django.utils import timezone
from django.core.validators import MinValueValidator, MaxValueValidator


class Store(models.Model):
    """餐廳模型"""
    name = models.CharField('餐廳名稱', max_length=200)
    description = models.TextField('餐廳描述', blank=True)
    phone = models.CharField('聯絡電話', max_length=20)
    address = models.TextField('地址', blank=True)
    tags = models.CharField('標籤', max_length=500, blank=True, help_text='用逗號分隔多個標籤')
    cover_image = models.ImageField('封面圖片', upload_to='stores/covers/', blank=True, null=True)
    menu_image = models.ImageField('菜單圖片', upload_to='stores/menus/', blank=True, null=True)
    min_order_amount = models.DecimalField('最低訂購金額', max_digits=8, decimal_places=2, default=0)
    delivery_fee = models.DecimalField('外送費', max_digits=8, decimal_places=2, default=0)
    is_active = models.BooleanField('啟用狀態', default=True)
    created_at = models.DateTimeField('建立時間', default=timezone.now)
    updated_at = models.DateTimeField('更新時間', auto_now=True)

    class Meta:
        verbose_name = '餐廳'
        verbose_name_plural = '餐廳'
        ordering = ['name']

    def __str__(self):
        return self.name

    def get_tags_list(self):
        """獲取標籤列表"""
        if self.tags:
            return [tag.strip() for tag in self.tags.split(',') if tag.strip()]
        return []

    def get_average_rating(self):
        """獲取平均評分"""
        reviews = self.reviews.filter(is_active=True)
        if reviews.exists():
            return reviews.aggregate(models.Avg('rating'))['rating__avg']
        return 0


class StoreReview(models.Model):
    """餐廳評價模型"""
    RATING_CHOICES = [
        (1, '1星'),
        (2, '2星'),
        (3, '3星'),
        (4, '4星'),
        (5, '5星'),
    ]

    store = models.ForeignKey(Store, on_delete=models.CASCADE, related_name='reviews', verbose_name='餐廳')
    user = models.ForeignKey('auth.User', on_delete=models.CASCADE, verbose_name='用戶', null=True, blank=True)
    anonymous_name = models.CharField('匿名用戶名稱', max_length=100, blank=True, help_text='未登錄用戶的顯示名稱')
    rating = models.IntegerField('評分', choices=RATING_CHOICES, validators=[MinValueValidator(1), MaxValueValidator(5)])
    comment = models.TextField('評價內容', blank=True)
    is_active = models.BooleanField('啟用狀態', default=True)
    created_at = models.DateTimeField('建立時間', default=timezone.now)
    updated_at = models.DateTimeField('更新時間', auto_now=True)

    class Meta:
        verbose_name = '餐廳評價'
        verbose_name_plural = '餐廳評價'
        ordering = ['-created_at']
        # 移除unique_together約束，因為匿名用戶可能沒有user

    def __str__(self):
        if self.user:
            return f'{self.store.name} - {self.user.username} 的評價'
        else:
            return f'{self.store.name} - {self.anonymous_name} 的評價'

    def get_display_name(self):
        """獲取顯示名稱"""
        if self.user:
            return self.user.username
        else:
            return self.anonymous_name or '匿名用戶'


class MenuItem(models.Model):
    """菜單項目模型"""
    CATEGORY_CHOICES = [
        ('appetizer', '開胃菜'),
        ('main_course', '主菜'),
        ('side_dish', '配菜'),
        ('dessert', '甜點'),
        ('beverage', '飲料'),
        ('other', '其他'),
    ]
    
    store = models.ForeignKey(Store, on_delete=models.CASCADE, related_name='menu_items', verbose_name='餐廳')
    name = models.CharField('菜名', max_length=200)
    description = models.TextField('描述', blank=True)
    price = models.DecimalField('價格', max_digits=8, decimal_places=2)
    category = models.CharField('分類', max_length=20, choices=CATEGORY_CHOICES, default='main_course')
    is_available = models.BooleanField('可點餐', default=True)
    is_popular = models.BooleanField('熱門菜色', default=False)
    image = models.ImageField('圖片', upload_to='menu_items/', blank=True, null=True)
    created_at = models.DateTimeField('建立時間', default=timezone.now)
    updated_at = models.DateTimeField('更新時間', auto_now=True)

    class Meta:
        verbose_name = '菜單項目'
        verbose_name_plural = '菜單項目'
        ordering = ['category', 'name']
        unique_together = ['store', 'name']

    def __str__(self):
        return f'{self.store.name} - {self.name}'

    def get_category_display_name(self):
        """獲取分類顯示名稱"""
        return dict(self.CATEGORY_CHOICES).get(self.category, self.category)


class StoreHours(models.Model):
    """餐廳營業時間模型"""
    DAY_CHOICES = [
        (0, '週一'),
        (1, '週二'),
        (2, '週三'),
        (3, '週四'),
        (4, '週五'),
        (5, '週六'),
        (6, '週日'),
    ]

    store = models.ForeignKey(Store, on_delete=models.CASCADE, related_name='hours', verbose_name='餐廳')
    day_of_week = models.IntegerField('星期', choices=DAY_CHOICES)
    open_time = models.TimeField('開門時間')
    close_time = models.TimeField('關門時間')
    is_closed = models.BooleanField('休息日', default=False)
    created_at = models.DateTimeField('建立時間', default=timezone.now)

    class Meta:
        verbose_name = '營業時間'
        verbose_name_plural = '營業時間'
        ordering = ['day_of_week']
        unique_together = ['store', 'day_of_week']

    def __str__(self):
        if self.is_closed:
            return f'{self.store.name} - {self.get_day_of_week_display()} 休息'
        return f'{self.store.name} - {self.get_day_of_week_display()} {self.open_time} - {self.close_time}'
