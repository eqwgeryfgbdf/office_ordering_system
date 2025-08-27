from django.urls import path
from . import views

app_name = 'api'

urlpatterns = [
    # 團購相關API
    path('group-buys/', views.GroupBuyListAPI.as_view(), name='group_buy_list'),
    path('group-buys/<int:pk>/', views.GroupBuyDetailAPI.as_view(), name='group_buy_detail'),
    path('group-buys/create/', views.GroupBuyCreateAPI.as_view(), name='group_buy_create'),
    
    # 餐廳相關API
    path('stores/', views.StoreListAPI.as_view(), name='store_list'),
    path('stores/<int:pk>/', views.StoreDetailAPI.as_view(), name='store_detail'),
    
    # 訂單相關API
    path('orders/', views.OrderListAPI.as_view(), name='order_list'),
    path('orders/<int:pk>/', views.OrderDetailAPI.as_view(), name='order_detail'),
    path('orders/create/', views.OrderCreateAPI.as_view(), name='order_create'),
]
