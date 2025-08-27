from django import forms
from .models import StoreReview, Store


class StoreReviewForm(forms.ModelForm):
    """餐廳評價表單"""
    
    # 匿名用戶名稱字段（僅在用戶未登錄時顯示）
    anonymous_name = forms.CharField(
        max_length=100,
        required=False,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': '請輸入您的暱稱（可選）'
        }),
        label='暱稱',
        help_text='未登錄用戶請輸入暱稱'
    )
    
    class Meta:
        model = StoreReview
        fields = ['rating', 'comment']
        widgets = {
            'rating': forms.Select(attrs={
                'class': 'form-select',
                'placeholder': '請選擇評分'
            }),
            'comment': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 4,
                'placeholder': '請分享您的用餐體驗...'
            })
        }
        labels = {
            'rating': '評分',
            'comment': '評價內容'
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # 如果用戶已登錄，隱藏匿名用戶名稱字段
        if hasattr(self, 'user') and self.user and self.user.is_authenticated:
            self.fields['anonymous_name'].widget = forms.HiddenInput()


class MenuImportForm(forms.Form):
    """菜單匯入表單"""
    store = forms.ModelChoiceField(
        queryset=Store.objects.filter(is_active=True),
        label='選擇餐廳',
        help_text='請選擇要匯入菜單的餐廳，或選擇"自動生成餐廳"來自動創建新餐廳',
        required=False
    )
    auto_create_store = forms.BooleanField(
        label='自動生成餐廳',
        help_text='勾選此選項將根據Excel文件中的餐廳名稱自動創建新餐廳',
        required=False,
        initial=False
    )
    excel_file = forms.FileField(
        label='Excel文件',
        help_text='請選擇包含菜單數據的Excel文件（.xlsx格式），支持最大50MB',
        widget=forms.FileInput(attrs={'accept': '.xlsx,.xls'})
    )
    
    def clean(self):
        """驗證表單"""
        cleaned_data = super().clean()
        store = cleaned_data.get('store')
        auto_create_store = cleaned_data.get('auto_create_store')
        
        if not store and not auto_create_store:
            raise forms.ValidationError('請選擇餐廳或勾選自動生成餐廳選項')
        
        return cleaned_data
    
    def clean_excel_file(self):
        """驗證Excel文件"""
        file = self.cleaned_data['excel_file']
        if not file.name.endswith(('.xlsx', '.xls')):
            raise forms.ValidationError('請上傳Excel文件（.xlsx或.xls格式）')
        
        if file.size > 50 * 1024 * 1024:  # 50MB限制
            raise forms.ValidationError('文件大小不能超過50MB')
        
        return file
