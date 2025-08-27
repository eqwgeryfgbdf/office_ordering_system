from django.db import models
from django.utils import timezone
from django.contrib.auth.models import User
from stores.models import Store


class GroupBuy(models.Model):
    """團購模型"""
    STATUS_CHOICES = [
        ('active', '進行中'),
        ('closed', '已結束'),
        ('cancelled', '已取消'),
    ]
    
    store = models.ForeignKey(Store, on_delete=models.CASCADE, verbose_name='餐廳')
    host = models.ForeignKey(User, on_delete=models.CASCADE, verbose_name='團購負責人', null=True, blank=True)
    anonymous_host_name = models.CharField('匿名發起人名稱', max_length=100, blank=True, help_text='未登錄用戶的顯示名稱')
    title = models.CharField('團購標題', max_length=200)
    description = models.TextField('團購說明', blank=True)
    end_time = models.DateTimeField('截止時間')
    min_order_amount = models.DecimalField('最低訂購金額', max_digits=8, decimal_places=2, default=0)
    status = models.CharField('狀態', max_length=20, choices=STATUS_CHOICES, default='active')
    is_public = models.BooleanField('公開團購', default=True)
    created_at = models.DateTimeField('建立時間', default=timezone.now)
    updated_at = models.DateTimeField('更新時間', auto_now=True)

    class Meta:
        verbose_name = '團購'
        verbose_name_plural = '團購'
        ordering = ['-created_at']

    def __str__(self):
        return f'{self.store.name} - {self.title}'

    def get_host_display_name(self):
        """獲取發起人顯示名稱"""
        if self.host:
            return self.host.username
        else:
            return self.anonymous_host_name or '匿名發起人'

    def is_active(self):
        """檢查團購是否進行中"""
        return self.status == 'active' and self.end_time > timezone.now()

    def get_total_amount(self):
        """獲取團購總金額"""
        return sum(order.get_total_price() for order in self.orders.all())

    def get_order_count(self):
        """獲取訂單數量"""
        return self.orders.count()

    def get_participant_count(self):
        """獲取參與人數"""
        return self.orders.values('user').distinct().count()

    def can_join(self, user):
        """檢查用戶是否可以加入團購"""
        if not self.is_active():
            return False, '團購已結束'
        
        if self.orders.filter(user=user).exists():
            return False, '您已經加入此團購'
        
        return True, '可以加入'

    def auto_close_if_expired(self):
        """自動關閉過期團購"""
        if self.end_time < timezone.now() and self.status == 'active':
            self.status = 'closed'
            self.save()


class GroupBuyInvitation(models.Model):
    """團購邀請模型（保留原有功能）"""
    group_buy = models.ForeignKey(GroupBuy, on_delete=models.CASCADE, verbose_name='團購')
    invited_user = models.ForeignKey(User, on_delete=models.CASCADE, verbose_name='被邀請用戶')
    invited_by = models.ForeignKey(User, on_delete=models.CASCADE, related_name='sent_invitations', verbose_name='邀請人', null=True, blank=True)
    anonymous_inviter_name = models.CharField('匿名邀請者名稱', max_length=100, blank=True, help_text='未登錄用戶的顯示名稱')
    message = models.TextField('邀請訊息', blank=True)
    is_accepted = models.BooleanField('已接受', default=False)
    created_at = models.DateTimeField('建立時間', default=timezone.now)

    class Meta:
        verbose_name = '團購邀請'
        verbose_name_plural = '團購邀請'
        ordering = ['-created_at']
        # 移除unique_together約束，因為匿名用戶可能沒有user

    def __str__(self):
        return f'{self.group_buy.title} 邀請 {self.invited_user.username}'

    def get_inviter_display_name(self):
        """獲取邀請者顯示名稱"""
        if self.invited_by:
            return self.invited_by.username
        else:
            return self.anonymous_inviter_name or '匿名邀請者'

    def accept(self):
        """接受邀請"""
        self.is_accepted = True
        self.save()

    def decline(self):
        """拒絕邀請"""
        self.delete()


class GroupBuyInviteLink(models.Model):
    """團購邀請連結模型"""
    group_buy = models.ForeignKey(GroupBuy, on_delete=models.CASCADE, verbose_name='團購')
    invite_code = models.CharField('邀請碼', max_length=20, unique=True, help_text='隨機生成的邀請碼')
    invited_by = models.ForeignKey(User, on_delete=models.CASCADE, related_name='created_invite_links', verbose_name='邀請人', null=True, blank=True)
    anonymous_inviter_name = models.CharField('匿名邀請者名稱', max_length=100, blank=True, help_text='未登錄用戶的顯示名稱')
    message = models.TextField('邀請訊息', blank=True)
    is_active = models.BooleanField('啟用狀態', default=True, help_text='是否啟用此邀請連結')
    max_uses = models.PositiveIntegerField('最大使用次數', default=0, help_text='0表示無限制')
    used_count = models.PositiveIntegerField('已使用次數', default=0, help_text='當前已使用次數')
    expires_at = models.DateTimeField('過期時間', null=True, blank=True, help_text='邀請連結過期時間，留空表示永不過期')
    created_at = models.DateTimeField('建立時間', default=timezone.now)

    class Meta:
        verbose_name = '團購邀請連結'
        verbose_name_plural = '團購邀請連結'
        ordering = ['-created_at']

    def __str__(self):
        return f'{self.group_buy.title} - 邀請碼: {self.invite_code}'

    def get_inviter_display_name(self):
        """獲取邀請者顯示名稱"""
        if self.invited_by:
            return self.invited_by.username
        else:
            return self.anonymous_inviter_name or '匿名邀請者'

    def is_valid(self):
        """檢查邀請連結是否有效"""
        if not self.is_active:
            return False
        
        if self.expires_at and timezone.now() > self.expires_at:
            return False
        
        if self.max_uses > 0 and self.used_count >= self.max_uses:
            return False
        
        return True

    def can_use(self):
        """檢查邀請連結是否可以使用"""
        return self.is_valid() and self.group_buy.is_active()

    def use_link(self):
        """使用邀請連結"""
        if self.can_use():
            self.used_count += 1
            self.save()
            return True
        return False

    def generate_invite_code(self):
        """生成隨機邀請碼"""
        import random
        import string
        
        # 生成8位隨機字符串，包含數字和大寫字母
        chars = string.ascii_uppercase + string.digits
        while True:
            code = ''.join(random.choice(chars) for _ in range(8))
            if not GroupBuyInviteLink.objects.filter(invite_code=code).exists():
                return code

    def save(self, *args, **kwargs):
        """保存時自動生成邀請碼"""
        if not self.invite_code:
            self.invite_code = self.generate_invite_code()
        super().save(*args, **kwargs)
