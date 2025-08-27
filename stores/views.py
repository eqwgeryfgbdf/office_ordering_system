from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.core.paginator import Paginator
from django.db.models import Q
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
import pandas as pd
import os
from .models import Store, StoreReview, MenuItem
from .forms import StoreReviewForm, MenuImportForm


def store_list(request):
    """餐廳列表頁面"""
    stores = Store.objects.filter(is_active=True)
    
    # 搜尋功能
    search_query = request.GET.get('search', '')
    if search_query:
        stores = stores.filter(
            Q(name__icontains=search_query) |
            Q(description__icontains=search_query) |
            Q(tags__icontains=search_query)
        )
    
    # 標籤篩選
    tag_filter = request.GET.get('tag', '')
    if tag_filter:
        stores = stores.filter(tags__icontains=tag_filter)
    
    # 分頁
    paginator = Paginator(stores, 12)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    # 獲取所有標籤
    all_tags = []
    for store in Store.objects.filter(is_active=True):
        all_tags.extend(store.get_tags_list())
    all_tags = list(set(all_tags))
    
    context = {
        'page_obj': page_obj,
        'search_query': search_query,
        'tag_filter': tag_filter,
        'all_tags': all_tags,
    }
    
    return render(request, 'stores/store_list.html', context)


def store_detail(request, store_id):
    """餐廳詳情頁面"""
    store = get_object_or_404(Store, id=store_id, is_active=True)
    reviews = store.reviews.filter(is_active=True).order_by('-created_at')
    
    # 處理評價表單
    if request.method == 'POST':
        form = StoreReviewForm(request.POST)
        if form.is_valid():
            review = form.save(commit=False)
            review.store = store
            
            # 如果用戶已登錄，設置用戶；否則設置為匿名用戶
            if request.user.is_authenticated:
                review.user = request.user
                # 檢查用戶是否已經評價過
                if StoreReview.objects.filter(store=store, user=request.user).exists():
                    messages.error(request, '您已經評價過這家餐廳了')
                    form = StoreReviewForm()
                else:
                    review.save()
                    messages.success(request, '評價提交成功！')
                    return redirect('store_detail', store_id=store.id)
            else:
                # 匿名用戶評價
                review.user = None
                review.anonymous_name = request.POST.get('anonymous_name', '匿名用戶')
                review.save()
                messages.success(request, '評價提交成功！')
                return redirect('store_detail', store_id=store.id)
    else:
        form = StoreReviewForm()
    
    context = {
        'store': store,
        'reviews': reviews,
        'form': form,
    }
    
    return render(request, 'stores/store_detail.html', context)


def store_review(request, store_id):
    """餐廳評價頁面 - 允許任何人評價"""
    store = get_object_or_404(Store, id=store_id, is_active=True)
    
    if request.method == 'POST':
        form = StoreReviewForm(request.POST)
        if form.is_valid():
            review = form.save(commit=False)
            review.store = store
            # 如果用戶已登錄，設置用戶；否則設置為匿名用戶
            if request.user.is_authenticated:
                review.user = request.user
            else:
                # 設置匿名用戶名稱
                review.user = None
                review.anonymous_name = request.POST.get('anonymous_name', '匿名用戶')
            review.save()
            
            messages.success(request, '評價提交成功！')
            return redirect('store_detail', store_id=store.id)
    else:
        form = StoreReviewForm()
    
    context = {
        'store': store,
        'form': form,
    }
    
    return render(request, 'stores/store_review.html', context)


def menu_import(request):
    """菜單匯入頁面 - 允許任何人匯入"""
    if request.method == 'POST':
        form = MenuImportForm(request.POST, request.FILES)
        if form.is_valid():
            store = form.cleaned_data['store']
            auto_create_store = form.cleaned_data['auto_create_store']
            excel_file = form.cleaned_data['excel_file']
            
            try:
                # 讀取Excel文件
                df = pd.read_excel(excel_file)
                
                # 檢查必要的列
                required_columns = ['餐廳', '餐點', '價格']
                missing_columns = [col for col in required_columns if col not in df.columns]
                
                if missing_columns:
                    messages.error(request, f'Excel文件缺少必要的列：{", ".join(missing_columns)}')
                    form = MenuImportForm()
                    return render(request, 'stores/menu_import.html', {'form': form})
                
                # 如果選擇自動生成餐廳，先處理餐廳數據
                stores_created = 0
                if auto_create_store:
                    # 獲取所有餐廳名稱（去重）
                    restaurant_names = df['餐廳'].dropna().unique()
                    
                    for restaurant_name in restaurant_names:
                        restaurant_name = restaurant_name.strip()
                        if restaurant_name:
                            # 檢查餐廳是否已存在
                            if not Store.objects.filter(name=restaurant_name).exists():
                                # 創建新餐廳
                                new_store = Store(
                                    name=restaurant_name,
                                    description=f'透過Excel匯入自動生成的餐廳：{restaurant_name}',
                                    phone='待補充',
                                    address='待補充',
                                    tags='自動生成',
                                    min_order_amount=0,
                                    delivery_fee=0,
                                    is_active=True
                                )
                                new_store.save()
                                stores_created += 1
                                messages.success(request, f'自動創建餐廳：{restaurant_name}')
                
                # 處理菜單數據
                success_count = 0
                error_count = 0
                errors = []
                
                for index, row in df.iterrows():
                    try:
                        # 跳過空行
                        if pd.isna(row['餐點']) or pd.isna(row['價格']):
                            continue
                        
                        # 確定要使用的餐廳
                        current_store = store
                        if auto_create_store:
                            restaurant_name = row['餐廳'].strip()
                            if restaurant_name:
                                current_store = Store.objects.get(name=restaurant_name)
                        
                        if not current_store:
                            continue
                        
                        # 檢查是否已存在相同的菜名（重複的只取一個）
                        if MenuItem.objects.filter(store=current_store, name=row['餐點']).exists():
                            continue  # 跳過已存在的菜名
                        
                        # 創建菜單項目
                        menu_item = MenuItem(
                            store=current_store,
                            name=row['餐點'],
                            description='',  # 暫時為空
                            price=float(row['價格']),
                            category='main_course',  # 默認分類
                            is_available=True,
                            is_popular=False
                        )
                        menu_item.save()
                        success_count += 1
                        
                    except Exception as e:
                        error_count += 1
                        errors.append(f'第{index+1}行：{str(e)}')
                
                # 顯示結果
                if auto_create_store and stores_created > 0:
                    messages.success(request, f'成功創建 {stores_created} 個新餐廳')
                if success_count > 0:
                    messages.success(request, f'成功匯入 {success_count} 個菜單項目')
                if error_count > 0:
                    messages.warning(request, f'有 {error_count} 個項目匯入失敗')
                    for error in errors[:5]:  # 只顯示前5個錯誤
                        messages.error(request, error)
                
                # 重定向到餐廳列表頁面
                return redirect('stores:store_list')
                
            except Exception as e:
                messages.error(request, f'匯入失敗：{str(e)}')
                form = MenuImportForm()
                
    else:
        form = MenuImportForm()
    
    context = {
        'form': form,
    }
    
    return render(request, 'stores/menu_import.html', context)


def get_menu_items(request, store_id):
    """獲取餐廳菜單項目 (AJAX)"""
    store = get_object_or_404(Store, id=store_id, is_active=True)
    menu_items = store.menu_items.filter(is_available=True).order_by('category', 'name')
    
    # 按分類分組
    menu_by_category = {}
    for item in menu_items:
        category = item.get_category_display_name()
        if category not in menu_by_category:
            menu_by_category[category] = []
        menu_by_category[category].append({
            'id': item.id,
            'name': item.name,
            'description': item.description,
            'price': float(item.price),
            'is_popular': item.is_popular
        })
    
    return JsonResponse({'menu_by_category': menu_by_category})
