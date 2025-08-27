from rest_framework import generics
from rest_framework.permissions import IsAuthenticated, AllowAny
from django.shortcuts import get_object_or_404

from group_buys.models import GroupBuy
from stores.models import Store
from orders.models import Order
from .serializers import (
    GroupBuySerializer, StoreSerializer, OrderSerializer
)

# 團購相關API視圖
class GroupBuyListAPI(generics.ListCreateAPIView):
    queryset = GroupBuy.objects.all()
    serializer_class = GroupBuySerializer
    permission_classes = [AllowAny]  # 允許任何人查看和創建團購

class GroupBuyDetailAPI(generics.RetrieveUpdateDestroyAPIView):
    queryset = GroupBuy.objects.all()
    serializer_class = GroupBuySerializer
    permission_classes = [AllowAny]  # 允許任何人查看，編輯和刪除需要認證

class GroupBuyCreateAPI(generics.CreateAPIView):
    serializer_class = GroupBuySerializer
    permission_classes = [AllowAny]  # 允許任何人創建團購

# 餐廳相關API視圖
class StoreListAPI(generics.ListAPIView):
    queryset = Store.objects.all()
    serializer_class = StoreSerializer
    permission_classes = [AllowAny]  # 允許任何人查看餐廳

class StoreDetailAPI(generics.RetrieveAPIView):
    queryset = Store.objects.all()
    serializer_class = StoreSerializer
    permission_classes = [AllowAny]  # 允許任何人查看餐廳詳情

# 訂單相關API視圖
class OrderListAPI(generics.ListCreateAPIView):
    serializer_class = OrderSerializer
    permission_classes = [AllowAny]  # 允許任何人查看和創建訂單
    
    def get_queryset(self):
        # 如果用戶已登錄，顯示其訂單；否則顯示所有訂單
        if self.request.user.is_authenticated:
            return Order.objects.filter(user=self.request.user)
        return Order.objects.all()

class OrderDetailAPI(generics.RetrieveUpdateDestroyAPIView):
    serializer_class = OrderSerializer
    permission_classes = [AllowAny]  # 允許任何人查看，編輯和刪除需要認證
    
    def get_queryset(self):
        # 如果用戶已登錄，顯示其訂單；否則顯示所有訂單
        if self.request.user.is_authenticated:
            return Order.objects.filter(user=self.request.user)
        return Order.objects.all()

class OrderCreateAPI(generics.CreateAPIView):
    serializer_class = OrderSerializer
    permission_classes = [AllowAny]  # 允許任何人創建訂單
