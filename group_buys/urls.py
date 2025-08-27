from django.urls import path
from . import views

app_name = 'group_buys'

urlpatterns = [
    path('', views.home, name='home'),
    path('list/', views.group_buy_list, name='group_buy_list'),
    path('<int:group_buy_id>/', views.group_buy_detail, name='group_buy_detail'),
    path('create/', views.create_group_buy, name='create_group_buy'),
    path('create/<int:store_id>/', views.create_group_buy, name='create_group_buy_for_store'),
    path('<int:group_buy_id>/edit/', views.edit_group_buy, name='edit_group_buy'),
    path('<int:group_buy_id>/cancel/', views.cancel_group_buy, name='cancel_group_buy'),
    path('<int:group_buy_id>/invite/', views.invite_users, name='invite_users'),
    path('<int:group_buy_id>/invite-link/', views.create_invite_link, name='create_invite_link'),
    path('<int:group_buy_id>/invite-links/', views.manage_invite_links, name='manage_invite_links'),
    path('invite/<str:invite_code>/', views.use_invite_link, name='use_invite_link'),
    path('invite-link/<int:invite_link_id>/toggle/', views.toggle_invite_link, name='toggle_invite_link'),
    path('invite-link/<int:invite_link_id>/delete/', views.delete_invite_link, name='delete_invite_link'),
    path('<int:group_buy_id>/stats/', views.group_buy_stats, name='group_buy_stats'),
]
