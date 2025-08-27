from django.contrib import admin
from .models import Store, StoreReview, StoreHours, MenuItem


@admin.register(Store)
class StoreAdmin(admin.ModelAdmin):
    list_display = ['name', 'phone', 'is_active', 'created_at']
    list_filter = ['is_active', 'created_at', 'tags']
    search_fields = ['name', 'description', 'phone', 'address']
    list_editable = ['is_active']
    readonly_fields = ['created_at', 'updated_at']
    
    fieldsets = (
        ('基本資訊', {
            'fields': ('name', 'description', 'phone', 'address')
        }),
        ('圖片', {
            'fields': ('cover_image', 'menu_image')
        }),
        ('設定', {
            'fields': ('tags', 'min_order_amount', 'delivery_fee', 'is_active')
        }),
        ('時間戳記', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )


@admin.register(StoreReview)
class StoreReviewAdmin(admin.ModelAdmin):
    list_display = ['store', 'user', 'rating', 'is_active', 'created_at']
    list_filter = ['rating', 'is_active', 'created_at']
    search_fields = ['store__name', 'user__username', 'comment']
    list_editable = ['is_active']
    readonly_fields = ['created_at', 'updated_at']


@admin.register(StoreHours)
class StoreHoursAdmin(admin.ModelAdmin):
    list_display = ['store', 'day_of_week', 'open_time', 'close_time', 'is_closed']
    list_filter = ['day_of_week', 'is_closed', 'store']
    search_fields = ['store__name']
    list_editable = ['open_time', 'close_time', 'is_closed']


@admin.register(MenuItem)
class MenuItemAdmin(admin.ModelAdmin):
    list_display = ['name', 'store', 'category', 'price', 'is_available', 'is_popular']
    list_filter = ['category', 'is_available', 'is_popular', 'store']
    search_fields = ['name', 'description', 'store__name']
    list_editable = ['price', 'is_available', 'is_popular']
    readonly_fields = ['created_at', 'updated_at']
    
    fieldsets = (
        ('基本資訊', {
            'fields': ('store', 'name', 'description', 'price', 'category')
        }),
        ('狀態', {
            'fields': ('is_available', 'is_popular')
        }),
        ('圖片', {
            'fields': ('image',)
        }),
        ('時間戳記', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
