from django.urls import path
from . import views

app_name = 'stores'

urlpatterns = [
    path('', views.store_list, name='store_list'),
    path('<int:store_id>/', views.store_detail, name='store_detail'),
    path('<int:store_id>/review/', views.store_review, name='store_review'),
    path('menu/import/', views.menu_import, name='menu_import'),
    path('<int:store_id>/menu/', views.get_menu_items, name='get_menu_items'),
]
