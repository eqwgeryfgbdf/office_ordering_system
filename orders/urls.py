from django.urls import path
from . import views

app_name = 'orders'

urlpatterns = [
    path('create/<int:group_buy_id>/', views.create_order, name='create_order'),
    path('<int:order_id>/edit/', views.edit_order, name='edit_order'),
    path('<int:order_id>/cancel/', views.cancel_order, name='cancel_order'),
    path('<int:order_id>/', views.order_detail, name='order_detail'),
    path('<int:order_id>/payment/', views.add_payment, name='add_payment'),
    path('my-orders/', views.my_orders, name='my_orders'),
    path('stats/<int:group_buy_id>/', views.order_stats, name='order_stats'),
]
