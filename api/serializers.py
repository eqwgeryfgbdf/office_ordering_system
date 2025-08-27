from rest_framework import serializers
from group_buys.models import GroupBuy
from stores.models import Store
from orders.models import Order
from accounts.models import UserProfile

class UserProfileSerializer(serializers.ModelSerializer):
    class Meta:
        model = UserProfile
        fields = ['id', 'phone', 'address', 'created_at']

class StoreSerializer(serializers.ModelSerializer):
    class Meta:
        model = Store
        fields = [
            'id', 'name', 'description', 'address', 'phone', 
            'opening_hours', 'delivery_fee', 'minimum_order', 
            'rating', 'image', 'created_at'
        ]

class GroupBuySerializer(serializers.ModelSerializer):
    organizer_name = serializers.CharField(source='organizer.username', read_only=True)
    store_name = serializers.CharField(source='store.name', read_only=True)
    
    class Meta:
        model = GroupBuy
        fields = [
            'id', 'title', 'description', 'store', 'store_name',
            'organizer', 'organizer_name', 'deadline', 'min_participants',
            'max_participants', 'current_participants', 'status',
            'created_at', 'updated_at'
        ]
        read_only_fields = ['organizer', 'current_participants', 'status', 'created_at', 'updated_at']

class OrderSerializer(serializers.ModelSerializer):
    user_name = serializers.CharField(source='user.username', read_only=True)
    group_buy_title = serializers.CharField(source='group_buy.title', read_only=True)
    
    class Meta:
        model = Order
        fields = [
            'id', 'user', 'user_name', 'group_buy', 'group_buy_title',
            'items', 'total_amount', 'status', 'created_at', 'updated_at'
        ]
        read_only_fields = ['user', 'total_amount', 'created_at', 'updated_at']
