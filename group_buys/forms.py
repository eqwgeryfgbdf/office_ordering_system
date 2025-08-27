from django import forms
from django.contrib.auth.models import User
from .models import GroupBuy, GroupBuyInvitation, GroupBuyInviteLink
from stores.models import Store


class GroupBuyForm(forms.ModelForm):
    """團購表單"""
    
    # 匿名發起人姓名字段（僅在未登錄時顯示）
    anonymous_host_name = forms.CharField(
        max_length=100,
        required=False,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': '請輸入您的姓名（未登錄用戶必填）'
        }),
        label='發起人姓名',
        help_text='未登錄用戶請填寫姓名'
    )
    
    class Meta:
        model = GroupBuy
        fields = ['store', 'title', 'description', 'end_time', 'min_order_amount', 'is_public']
        widgets = {
            'store': forms.Select(attrs={
                'class': 'form-select',
                'placeholder': '請選擇餐廳'
            }),
            'title': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': '請輸入團購標題'
            }),
            'description': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 4,
                'placeholder': '請輸入團購說明...'
            }),
            'end_time': forms.DateTimeInput(attrs={
                'class': 'form-control',
                'type': 'datetime-local'
            }),
            'min_order_amount': forms.NumberInput(attrs={
                'class': 'form-control',
                'placeholder': '最低訂購金額',
                'min': '0',
                'step': '0.01'
            }),
            'is_public': forms.CheckboxInput(attrs={
                'class': 'form-check-input'
            })
        }
        labels = {
            'store': '餐廳',
            'title': '團購標題',
            'description': '團購說明',
            'end_time': '截止時間',
            'min_order_amount': '最低訂購金額',
            'is_public': '公開團購'
        }

    def clean_end_time(self):
        """驗證截止時間"""
        end_time = self.cleaned_data['end_time']
        from django.utils import timezone
        
        if end_time <= timezone.now():
            raise forms.ValidationError('截止時間必須在當前時間之後')
        
        return end_time
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        
        # 只在創建新團購時設置默認值
        if not kwargs.get('instance'):
            from django.utils import timezone
            from datetime import datetime, time
            
            # 設置標題默認值
            self.fields['title'].initial = '當日午餐'
            
            # 設置截止時間默認值為當日或次日早上10:30
            now = timezone.now()
            today = now.date()
            default_time = time(10, 30)  # 10:30
            
            # 轉換當前時間到台北時區進行比較
            import pytz
            tz = pytz.timezone('Asia/Taipei')
            now_taipei = now.astimezone(tz)
            
            # 如果當前時間已經過了今天的10:30，則設置為明天的10:30
            if now_taipei.time() >= default_time:
                from datetime import timedelta
                tomorrow = today + timedelta(days=1)
                default_datetime = timezone.make_aware(
                    datetime.combine(tomorrow, default_time)
                )
            else:
                default_datetime = timezone.make_aware(
                    datetime.combine(today, default_time)
                )
            
            self.fields['end_time'].initial = default_datetime


class GroupBuyInvitationForm(forms.ModelForm):
    """團購邀請表單"""
    
    # 匿名邀請者姓名字段（僅在未登錄時顯示）
    anonymous_inviter_name = forms.CharField(
        max_length=100,
        required=False,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': '請輸入您的姓名（未登錄用戶必填）'
        }),
        label='邀請者姓名',
        help_text='未登錄用戶請填寫姓名'
    )
    
    class Meta:
        model = GroupBuyInvitation
        fields = ['invited_user', 'message']
        widgets = {
            'invited_user': forms.Select(attrs={
                'class': 'form-select',
                'placeholder': '請選擇要邀請的用戶'
            }),
            'message': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 3,
                'placeholder': '邀請訊息（可選）...'
            })
        }
        labels = {
            'invited_user': '邀請用戶',
            'message': '邀請訊息'
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # 只顯示活躍用戶
        self.fields['invited_user'].queryset = User.objects.filter(is_active=True)


class GroupBuyInviteLinkForm(forms.ModelForm):
    """團購邀請連結表單"""
    
    # 匿名邀請者姓名字段（僅在未登錄時顯示）
    anonymous_inviter_name = forms.CharField(
        max_length=100,
        required=False,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': '請輸入您的姓名（未登錄用戶必填）'
        }),
        label='邀請者姓名',
        help_text='未登錄用戶請填寫姓名'
    )
    
    class Meta:
        model = GroupBuyInviteLink
        fields = ['message', 'max_uses', 'expires_at', 'is_active']
        widgets = {
            'message': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 3,
                'placeholder': '邀請訊息（可選）...'
            }),
            'max_uses': forms.NumberInput(attrs={
                'class': 'form-control',
                'placeholder': '最大使用次數',
                'min': '0',
                'help_text': '0表示無限制'
            }),
            'expires_at': forms.DateTimeInput(attrs={
                'class': 'form-control',
                'type': 'datetime-local'
            }),
            'is_active': forms.CheckboxInput(attrs={
                'class': 'form-check-input'
            })
        }
        labels = {
            'message': '邀請訊息',
            'max_uses': '最大使用次數',
            'expires_at': '過期時間',
            'is_active': '啟用狀態'
        }
        help_texts = {
            'max_uses': '0表示無限制使用次數',
            'expires_at': '留空表示永不過期',
            'is_active': '是否啟用此邀請連結'
        }
