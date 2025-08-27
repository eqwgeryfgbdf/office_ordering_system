from django.db import models
from django.utils import timezone
from django.contrib.auth.models import User
from group_buys.models import GroupBuy


class Order(models.Model):
    """訂單模型"""
    PAYMENT_STATUS_CHOICES = [
        ('unpaid', '未付款'),
        ('paid', '已付款'),
        ('cancelled', '已取消'),
    ]
    
    group_buy = models.ForeignKey(GroupBuy, on_delete=models.CASCADE, related_name='orders', verbose_name='團購')
    user = models.ForeignKey(User, on_delete=models.CASCADE, verbose_name='用戶', null=True, blank=True)
    anonymous_name = models.CharField('匿名用戶名稱', max_length=100, blank=True, help_text='未登錄用戶的顯示名稱')
    meal_name = models.CharField('餐點名稱', max_length=200)
    price = models.DecimalField('單價', max_digits=8, decimal_places=2)
    quantity = models.PositiveIntegerField('數量', default=1)
    remark = models.TextField('備註', blank=True)
    payment_status = models.CharField('付款狀態', max_length=20, choices=PAYMENT_STATUS_CHOICES, default='unpaid')
    created_at = models.DateTimeField('建立時間', default=timezone.now)
    updated_at = models.DateTimeField('更新時間', auto_now=True)

    class Meta:
        verbose_name = '訂單'
        verbose_name_plural = '訂單'
        ordering = ['-created_at']
        # 移除unique_together約束，因為匿名用戶可能沒有user

    def __str__(self):
        if self.user:
            return f'{self.user.username} - {self.meal_name} x{self.quantity}'
        else:
            return f'{self.anonymous_name} - {self.meal_name} x{self.quantity}'

    def get_total_price(self):
        """獲取訂單總價"""
        return self.price * self.quantity

    def can_edit(self, user):
        """檢查用戶是否可以編輯訂單"""
        if not self.group_buy.is_active():
            return False, '團購已結束'
        
        # 匿名用戶可以編輯自己的訂單（通過匿名名稱驗證）
        if not user.is_authenticated:
            # 這裡需要額外的驗證邏輯，比如通過session或cookie
            return True, '可以編輯（匿名用戶）'
        
        if self.user != user:
            return False, '您只能編輯自己的訂單'
        
        return True, '可以編輯'

    def can_cancel(self, user):
        """檢查用戶是否可以取消訂單"""
        if not self.group_buy.is_active():
            return False, '團購已結束'
        
        # 匿名用戶可以取消自己的訂單（通過匿名名稱驗證）
        if not user.is_authenticated:
            # 這裡需要額外的驗證邏輯，比如通過session或cookie
            return True, '可以取消（匿名用戶）'
        
        if self.user != user:
            return False, '您只能取消自己的訂單'
        
        if self.payment_status == 'paid':
            return False, '已付款的訂單無法取消'
        
        return True, '可以取消'

    def get_display_name(self):
        """獲取顯示名稱"""
        if self.user:
            return self.user.username
        else:
            return self.anonymous_name or '匿名用戶'


class OrderHistory(models.Model):
    """訂單歷史記錄模型"""
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name='history', verbose_name='訂單')
    action = models.CharField('操作', max_length=50)
    description = models.TextField('描述', blank=True)
    created_by = models.ForeignKey(User, on_delete=models.CASCADE, verbose_name='操作者', null=True, blank=True)
    created_at = models.DateTimeField('操作時間', default=timezone.now)

    class Meta:
        verbose_name = '訂單歷史'
        verbose_name_plural = '訂單歷史'
        ordering = ['-created_at']

    def __str__(self):
        if self.created_by:
            return f'{self.order} - {self.action} by {self.created_by.username}'
        else:
            return f'{self.order} - {self.action} by 匿名用戶'


class Payment(models.Model):
    """付款記錄模型"""
    PAYMENT_METHOD_CHOICES = [
        ('cash', '現金'),
        ('transfer', '轉帳'),
        ('line_pay', 'Line Pay'),
        ('other', '其他'),
    ]
    
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name='payments', verbose_name='訂單')
    amount = models.DecimalField('付款金額', max_digits=8, decimal_places=2)
    payment_method = models.CharField('付款方式', max_length=20, choices=PAYMENT_METHOD_CHOICES)
    reference_number = models.CharField('參考號碼', max_length=100, blank=True)
    notes = models.TextField('備註', blank=True)
    paid_at = models.DateTimeField('付款時間', default=timezone.now)
    created_by = models.ForeignKey(User, on_delete=models.CASCADE, verbose_name='記錄者', null=True, blank=True)
    anonymous_name = models.CharField('匿名用戶名稱', max_length=100, blank=True, help_text='未登錄用戶的顯示名稱')

    class Meta:
        verbose_name = '付款記錄'
        verbose_name_plural = '付款記錄'
        ordering = ['-paid_at']

    def __str__(self):
        return f'{self.order} - {self.amount} ({self.get_payment_method_display()})'

    def get_display_name(self):
        """獲取顯示名稱"""
        if self.created_by:
            return self.created_by.username
        else:
            return self.anonymous_name or '匿名用戶'

    def save(self, *args, **kwargs):
        """保存時自動更新訂單付款狀態"""
        super().save(*args, **kwargs)
        
        # 更新訂單付款狀態
        if self.amount >= self.order.get_total_price():
            self.order.payment_status = 'paid'
            self.order.save()
            
            # 記錄歷史
            OrderHistory.objects.create(
                order=self.order,
                action='payment_completed',
                description=f'付款完成 - {self.get_payment_method_display()}',
                created_by=self.created_by
            )
