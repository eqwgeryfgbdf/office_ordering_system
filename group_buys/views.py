from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.core.paginator import Paginator
from django.db.models import Q
from django.utils import timezone
from django.http import JsonResponse
from .models import GroupBuy, GroupBuyInvitation, GroupBuyInviteLink
from .forms import GroupBuyForm, GroupBuyInvitationForm, GroupBuyInviteLinkForm
from stores.models import Store


def home(request):
    """首頁"""
    # 獲取進行中的團購
    active_group_buys = GroupBuy.objects.filter(
        status='active',
        end_time__gt=timezone.now()
    ).order_by('-created_at')[:6]
    
    # 獲取熱門餐廳
    popular_stores = Store.objects.filter(is_active=True).order_by('-created_at')[:8]
    
    # 獲取最近的團購記錄
    recent_group_buys = GroupBuy.objects.filter(
        status='closed'
    ).order_by('-created_at')[:5]
    
    context = {
        'active_group_buys': active_group_buys,
        'popular_stores': popular_stores,
        'recent_group_buys': recent_group_buys,
    }
    
    return render(request, 'group_buys/home.html', context)


def group_buy_list(request):
    """團購列表頁面"""
    group_buys = GroupBuy.objects.all()
    
    # 狀態篩選
    status_filter = request.GET.get('status', '')
    if status_filter:
        group_buys = group_buys.filter(status=status_filter)
    
    # 搜尋功能
    search_query = request.GET.get('search', '')
    if search_query:
        group_buys = group_buys.filter(
            Q(title__icontains=search_query) |
            Q(store__name__icontains=search_query) |
            Q(description__icontains=search_query)
        )
    
    # 分頁
    paginator = Paginator(group_buys, 12)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    # 為每個團購預先計算用戶是否已參與
    for group_buy in page_obj:
        if request.user.is_authenticated:
            group_buy.user_has_joined = group_buy.orders.filter(user=request.user).exists()
        else:
            group_buy.user_has_joined = False
    
    context = {
        'page_obj': page_obj,
        'status_filter': status_filter,
        'search_query': search_query,
    }
    
    return render(request, 'group_buys/group_buy_list.html', context)


def group_buy_detail(request, group_buy_id):
    """團購詳情頁面"""
    group_buy = get_object_or_404(GroupBuy, id=group_buy_id)
    
    # 自動關閉過期團購
    group_buy.auto_close_if_expired()
    
    # 獲取訂單統計
    orders = group_buy.orders.all()
    total_amount = sum(order.get_total_price() for order in orders)
    participant_count = orders.values('user').distinct().count()
    
    # 檢查用戶是否可以加入
    can_join = False
    join_message = ''
    user_has_joined = False
    
    if request.user.is_authenticated:
        can_join, join_message = group_buy.can_join(request.user)
        user_has_joined = group_buy.orders.filter(user=request.user).exists()
    else:
        # 未登錄用戶也可以查看團購詳情
        can_join = False
        join_message = '請登錄後參與團購'
        user_has_joined = False
    
    context = {
        'group_buy': group_buy,
        'orders': orders,
        'total_amount': total_amount,
        'participant_count': participant_count,
        'can_join': can_join,
        'join_message': join_message,
        'user_has_joined': user_has_joined,
    }
    
    return render(request, 'group_buys/group_buy_detail.html', context)


def create_group_buy(request, store_id=None):
    """創建團購 - 允許任何人創建"""
    store = None
    if store_id:
        store = get_object_or_404(Store, id=store_id)
    
    if request.method == 'POST':
        form = GroupBuyForm(request.POST)
        if form.is_valid():
            group_buy = form.save(commit=False)
            # 如果用戶已登錄，設置為發起人；否則設置為匿名用戶
            if request.user.is_authenticated:
                group_buy.host = request.user
            else:
                group_buy.host = None
                group_buy.anonymous_host_name = request.POST.get('anonymous_host_name', '匿名發起人')
            group_buy.save()
            
            messages.success(request, '團購創建成功！')
            return redirect('group_buys:group_buy_detail', group_buy_id=group_buy.id)
    else:
        initial_data = {}
        if store:
            initial_data['store'] = store
        form = GroupBuyForm(initial=initial_data)
    
    context = {
        'form': form,
        'store': store,
    }
    
    return render(request, 'group_buys/create_group_buy.html', context)


def edit_group_buy(request, group_buy_id):
    """編輯團購 - 允許任何人編輯（但需要驗證身份）"""
    group_buy = get_object_or_404(GroupBuy, id=group_buy_id)
    
    # 檢查權限（如果用戶已登錄）
    if request.user.is_authenticated:
        if group_buy.host != request.user:
            messages.error(request, '您沒有權限編輯此團購')
            return redirect('group_buys:group_buy_detail', group_buy_id=group_buy.id)
    else:
        # 匿名用戶需要額外的驗證邏輯
        # 這裡可以通過session或cookie來驗證身份
        pass
    
    if request.method == 'POST':
        form = GroupBuyForm(request.POST, instance=group_buy)
        if form.is_valid():
            form.save()
            messages.success(request, '團購更新成功！')
            return redirect('group_buys:group_buy_detail', group_buy_id=group_buy.id)
    else:
        form = GroupBuyForm(instance=group_buy)
    
    context = {
        'form': form,
        'group_buy': group_buy,
    }
    
    return render(request, 'group_buys/edit_group_buy.html', context)


def cancel_group_buy(request, group_buy_id):
    """取消團購 - 允許任何人取消（但需要驗證身份）"""
    group_buy = get_object_or_404(GroupBuy, id=group_buy_id)
    
    # 檢查權限（如果用戶已登錄）
    if request.user.is_authenticated:
        if group_buy.host != request.user:
            messages.error(request, '您沒有權限取消此團購')
            return redirect('group_buys:group_buy_detail', group_buy_id=group_buy.id)
    else:
        # 匿名用戶需要額外的驗證邏輯
        # 這裡可以通過session或cookie來驗證身份
        pass
    
    if request.method == 'POST':
        group_buy.status = 'cancelled'
        group_buy.save()
        messages.success(request, '團購已取消')
        return redirect('group_buys:group_buy_detail', group_buy_id=group_buy.id)
    
    return render(request, 'group_buys/cancel_group_buy.html', {'group_buy': group_buy})


def invite_users(request, group_buy_id):
    """邀請用戶加入團購 - 允許任何人邀請（但需要驗證身份）"""
    group_buy = get_object_or_404(GroupBuy, id=group_buy_id)
    
    # 檢查權限（如果用戶已登錄）
    if request.user.is_authenticated:
        if group_buy.host != request.user:
            messages.error(request, '您沒有權限邀請用戶')
            return redirect('group_buys:group_buy_detail', group_buy_id=group_buy.id)
    else:
        # 匿名用戶需要額外的驗證邏輯
        # 這裡可以通過session或cookie來驗證身份
        pass
    
    if request.method == 'POST':
        form = GroupBuyInvitationForm(request.POST)
        if form.is_valid():
            invitation = form.save(commit=False)
            invitation.group_buy = group_buy
            # 如果用戶已登錄，設置邀請者；否則設置為匿名用戶
            if request.user.is_authenticated:
                invitation.invited_by = request.user
            else:
                invitation.invited_by = None
                invitation.anonymous_inviter_name = request.POST.get('anonymous_inviter_name', '匿名邀請者')
            invitation.save()
            
            if request.user.is_authenticated:
                messages.success(request, f'已邀請 {invitation.invited_user.username} 加入團購')
            else:
                messages.success(request, f'已邀請 {invitation.invited_user.username} 加入團購')
            return redirect('group_buys:group_buy_detail', group_buy_id=group_buy.id)
    else:
        form = GroupBuyInvitationForm()
    
    context = {
        'form': form,
        'group_buy': group_buy,
    }
    
    return render(request, 'group_buys/invite_users.html', context)


def group_buy_stats(request, group_buy_id):
    """團購統計數據 (AJAX) - 允許任何人查看"""
    group_buy = get_object_or_404(GroupBuy, id=group_buy_id)
    
    orders = group_buy.orders.all()
    total_amount = sum(order.get_total_price() for order in orders)
    participant_count = orders.values('user').distinct().count()
    
    # 餐點統計
    meal_stats = {}
    for order in orders:
        meal_name = order.meal_name
        if meal_name in meal_stats:
            meal_stats[meal_name]['quantity'] += order.quantity
            meal_stats[meal_name]['total_price'] += order.get_total_price()
        else:
            meal_stats[meal_name] = {
                'quantity': order.quantity,
                'total_price': order.get_total_price()
            }
    
    data = {
        'total_amount': float(total_amount),
        'participant_count': participant_count,
        'meal_stats': meal_stats,
    }
    
    return JsonResponse(data)


def create_invite_link(request, group_buy_id):
    """創建團購邀請連結 - 允許任何人創建（但需要驗證身份）"""
    group_buy = get_object_or_404(GroupBuy, id=group_buy_id)
    
    # 檢查權限（如果用戶已登錄）
    if request.user.is_authenticated:
        if group_buy.host != request.user:
            messages.error(request, '您沒有權限創建邀請連結')
            return redirect('group_buys:group_buy_detail', group_buy_id=group_buy.id)
    else:
        # 匿名用戶需要額外的驗證邏輯
        # 這裡可以通過session或cookie來驗證身份
        pass
    
    if request.method == 'POST':
        form = GroupBuyInviteLinkForm(request.POST)
        if form.is_valid():
            invite_link = form.save(commit=False)
            invite_link.group_buy = group_buy
            # 如果用戶已登錄，設置邀請者；否則設置為匿名用戶
            if request.user.is_authenticated:
                invite_link.invited_by = request.user
            else:
                invite_link.invited_by = None
                invite_link.anonymous_inviter_name = request.POST.get('anonymous_inviter_name', '匿名邀請者')
            invite_link.save()
            
            messages.success(request, f'邀請連結創建成功！邀請碼：{invite_link.invite_code}')
            return redirect('group_buys:manage_invite_links', group_buy_id=group_buy.id)
    else:
        form = GroupBuyInviteLinkForm()
    
    context = {
        'form': form,
        'group_buy': group_buy,
    }
    
    return render(request, 'group_buys/create_invite_link.html', context)


def manage_invite_links(request, group_buy_id):
    """管理團購邀請連結"""
    group_buy = get_object_or_404(GroupBuy, id=group_buy_id)
    
    # 檢查權限（如果用戶已登錄）
    if request.user.is_authenticated:
        if group_buy.host != request.user:
            messages.error(request, '您沒有權限管理邀請連結')
            return redirect('group_buys:group_buy_detail', group_buy_id=group_buy.id)
    else:
        # 匿名用戶需要額外的驗證邏輯
        pass
    
    invite_links = group_buy.groupbuyinvitelink_set.all().order_by('-created_at')
    
    context = {
        'group_buy': group_buy,
        'invite_links': invite_links,
    }
    
    return render(request, 'group_buys/manage_invite_links.html', context)


def use_invite_link(request, invite_code):
    """使用邀請連結加入團購"""
    invite_link = get_object_or_404(GroupBuyInviteLink, invite_code=invite_code)
    
    if not invite_link.can_use():
        messages.error(request, '此邀請連結已失效或過期')
        return redirect('group_buys:home')
    
    if request.user.is_authenticated:
        # 檢查用戶是否已經加入此團購
        if invite_link.group_buy.orders.filter(user=request.user).exists():
            messages.warning(request, '您已經加入此團購')
            return redirect('group_buys:group_buy_detail', group_buy_id=invite_link.group_buy.id)
        
        # 使用邀請連結
        invite_link.use_link()
        messages.success(request, f'成功加入團購：{invite_link.group_buy.title}')
        return redirect('group_buys:group_buy_detail', group_buy_id=invite_link.group_buy.id)
    else:
        # 未登錄用戶，重定向到團購詳情頁面，提示登錄
        messages.info(request, f'請登錄後使用邀請連結加入團購：{invite_link.group_buy.title}')
        return redirect('group_buys:group_buy_detail', group_buy_id=invite_link.group_buy.id)


def toggle_invite_link(request, invite_link_id):
    """啟用/禁用邀請連結"""
    invite_link = get_object_or_404(GroupBuyInviteLink, id=invite_link_id)
    group_buy = invite_link.group_buy
    
    # 檢查權限（如果用戶已登錄）
    if request.user.is_authenticated:
        if group_buy.host != request.user:
            messages.error(request, '您沒有權限管理此邀請連結')
            return redirect('group_buys:manage_invite_links', group_buy_id=group_buy.id)
    else:
        # 匿名用戶需要額外的驗證邏輯
        pass
    
    invite_link.is_active = not invite_link.is_active
    invite_link.save()
    
    status = '啟用' if invite_link.is_active else '禁用'
    messages.success(request, f'邀請連結已{status}')
    return redirect('group_buys:manage_invite_links', group_buy_id=group_buy.id)


def delete_invite_link(request, invite_link_id):
    """刪除邀請連結"""
    invite_link = get_object_or_404(GroupBuyInviteLink, id=invite_link_id)
    group_buy = invite_link.group_buy
    
    # 檢查權限（如果用戶已登錄）
    if request.user.is_authenticated:
        if group_buy.host != request.user:
            messages.error(request, '您沒有權限刪除此邀請連結')
            return redirect('group_buys:manage_invite_links', group_buy_id=group_buy.id)
    else:
        # 匿名用戶需要額外的驗證邏輯
        pass
    
    invite_link.delete()
    messages.success(request, '邀請連結已刪除')
    return redirect('group_buys:manage_invite_links', group_buy_id=group_buy.id)
