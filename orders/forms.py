from django import forms
from .models import Order, Payment


class OrderForm(forms.ModelForm):
    """訂單表單"""
    
    # 添加匿名用戶名稱字段（僅在未登錄時顯示）
    anonymous_name = forms.CharField(
        max_length=100,
        required=False,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': '請輸入您的姓名（未登錄用戶必填）'
        }),
        label='姓名',
        help_text='未登錄用戶請填寫姓名'
    )
    
    class Meta:
        model = Order
        fields = ['meal_name', 'price', 'quantity', 'remark']
        widgets = {
            'meal_name': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': '請輸入餐點名稱'
            }),
            'price': forms.NumberInput(attrs={
                'class': 'form-control',
                'placeholder': '單價',
                'min': '0',
                'step': '0.01'
            }),
            'quantity': forms.NumberInput(attrs={
                'class': 'form-control',
                'placeholder': '數量',
                'min': '1'
            }),
            'remark': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 3,
                'placeholder': '備註（可選）...'
            })
        }
        labels = {
            'meal_name': '餐點名稱',
            'price': '單價',
            'quantity': '數量',
            'remark': '備註'
        }

    def clean_price(self):
        """驗證價格"""
        price = self.cleaned_data['price']
        if price <= 0:
            raise forms.ValidationError('價格必須大於0')
        return price

    def clean_quantity(self):
        """驗證數量"""
        quantity = self.cleaned_data['quantity']
        if quantity <= 0:
            raise forms.ValidationError('數量必須大於0')
        return quantity


class PaymentForm(forms.ModelForm):
    """付款表單"""
    
    # 匿名用戶名稱字段（僅在未登錄時顯示）
    anonymous_name = forms.CharField(
        max_length=100,
        required=False,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': '請輸入您的姓名（未登錄用戶必填）'
        }),
        label='姓名',
        help_text='未登錄用戶請填寫姓名'
    )
    
    class Meta:
        model = Payment
        fields = ['amount', 'payment_method', 'reference_number', 'notes']
        widgets = {
            'amount': forms.NumberInput(attrs={
                'class': 'form-control',
                'placeholder': '付款金額',
                'min': '0',
                'step': '0.01'
            }),
            'payment_method': forms.Select(attrs={
                'class': 'form-control',
                'placeholder': '請選擇付款方式'
            }),
            'reference_number': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': '參考號碼（可選）'
            }),
            'notes': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 3,
                'placeholder': '備註（可選）...'
            })
        }
        labels = {
            'amount': '付款金額',
            'payment_method': '付款方式',
            'reference_number': '參考號碼',
            'notes': '備註'
        }

    def clean_amount(self):
        """驗證付款金額"""
        amount = self.cleaned_data['amount']
        if amount <= 0:
            raise forms.ValidationError('付款金額必須大於0')
        return amount
