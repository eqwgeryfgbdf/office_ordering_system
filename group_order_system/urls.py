"""
URL configuration for group_order_system project.
"""
from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    path('admin/', admin.site.urls),
    path('accounts/', include('allauth.urls')),
    path('', include('group_buys.urls')),
    path('stores/', include('stores.urls')),
    path('orders/', include('orders.urls')),
    path('api/', include('api.urls')),
]

# 開發環境下的靜態文件和媒體文件
if settings.DEBUG:
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
