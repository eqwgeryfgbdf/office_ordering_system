from django.contrib import admin
from .models import Order, OrderHistory, Payment


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ['user', 'group_buy', 'meal_name', 'price', 'quantity', 'payment_status', 'created_at']
    list_filter = ['payment_status', 'created_at', 'group_buy__store', 'group_buy__status']
    search_fields = ['user__username', 'meal_name', 'group_buy__title', 'group_buy__store__name']
    list_editable = ['payment_status']
    readonly_fields = ['created_at', 'updated_at']
    
    fieldsets = (
        ('基本資訊', {
            'fields': ('group_buy', 'user', 'meal_name', 'price', 'quantity')
        }),
        ('狀態', {
            'fields': ('payment_status', 'remark')
        }),
        ('時間戳記', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )


@admin.register(OrderHistory)
class OrderHistoryAdmin(admin.ModelAdmin):
    list_display = ['order', 'action', 'created_by', 'created_at']
    list_filter = ['action', 'created_at']
    search_fields = ['order__meal_name', 'order__user__username', 'description']
    readonly_fields = ['created_at']


@admin.register(Payment)
class PaymentAdmin(admin.ModelAdmin):
    list_display = ['order', 'amount', 'payment_method', 'paid_at', 'created_by']
    list_filter = ['payment_method', 'paid_at']
    search_fields = ['order__meal_name', 'order__user__username', 'reference_number']
    readonly_fields = ['paid_at']
    
    fieldsets = (
        ('付款資訊', {
            'fields': ('order', 'amount', 'payment_method')
        }),
        ('詳細資訊', {
            'fields': ('reference_number', 'notes')
        }),
        ('時間', {
            'fields': ('paid_at', 'created_by')
        }),
    )
