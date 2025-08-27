from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import JsonResponse
from django.utils import timezone
from .models import Order, OrderHistory, Payment
from .forms import OrderForm, PaymentForm
from group_buys.models import GroupBuy


def create_order(request, group_buy_id):
    """創建訂單 - 允許任何人創建"""
    group_buy = get_object_or_404(GroupBuy, id=group_buy_id)
    
    # 檢查團購狀態
    if not group_buy.is_active():
        messages.error(request, '團購已結束，無法新增訂單')
        return redirect('group_buys:group_buy_detail', group_buy_id=group_buy.id)
    
    # 檢查用戶是否已加入（如果已登錄）
    if request.user.is_authenticated and group_buy.orders.filter(user=request.user).exists():
        messages.warning(request, '您已經加入此團購')
        return redirect('group_buys:group_buy_detail', group_buy_id=group_buy.id)
    
    if request.method == 'POST':
        form = OrderForm(request.POST)
        if form.is_valid():
            order = form.save(commit=False)
            order.group_buy = group_buy
            # 如果用戶已登錄，設置用戶；否則設置為匿名用戶
            if request.user.is_authenticated:
                order.user = request.user
            else:
                # 設置匿名用戶名稱
                order.user = None
                order.anonymous_name = request.POST.get('anonymous_name', '匿名用戶')
            order.save()
            
            # 記錄歷史（如果用戶已登錄）
            if request.user.is_authenticated:
                OrderHistory.objects.create(
                    order=order,
                    action='order_created',
                    description='新增訂單',
                    created_by=request.user
                )
            
            messages.success(request, '訂單創建成功！')
            return redirect('group_buys:group_buy_detail', group_buy_id=group_buy.id)
    else:
        form = OrderForm()
    
    context = {
        'form': form,
        'group_buy': group_buy,
    }
    
    return render(request, 'orders/create_order.html', context)


def edit_order(request, order_id):
    """編輯訂單 - 允許任何人編輯（但需要驗證身份）"""
    order = get_object_or_404(Order, id=order_id)
    
    # 檢查權限
    can_edit, message = order.can_edit(request.user)
    if not can_edit:
        messages.error(request, message)
        return redirect('group_buys:group_buy_detail', group_buy_id=order.group_buy.id)
    
    if request.method == 'POST':
        form = OrderForm(request.POST, instance=order)
        if form.is_valid():
            form.save()
            
            # 記錄歷史（如果用戶已登錄）
            if request.user.is_authenticated:
                OrderHistory.objects.create(
                    order=order,
                    action='order_updated',
                    description='更新訂單',
                    created_by=request.user
                )
            
            messages.success(request, '訂單更新成功！')
            return redirect('group_buys:group_buy_detail', group_buy_id=order.group_buy.id)
    else:
        form = OrderForm(instance=order)
    
    context = {
        'form': form,
        'order': order,
    }
    
    return render(request, 'orders/edit_order.html', context)


def cancel_order(request, order_id):
    """取消訂單 - 允許任何人取消（但需要驗證身份）"""
    order = get_object_or_404(Order, id=order_id)
    
    # 檢查權限
    can_cancel, message = order.can_cancel(request.user)
    if not can_cancel:
        messages.error(request, message)
        return redirect('group_buys:group_buy_detail', group_buy_id=order.group_buy.id)
    
    if request.method == 'POST':
        # 記錄歷史（如果用戶已登錄）
        if request.user.is_authenticated:
            OrderHistory.objects.create(
                order=order,
                action='order_cancelled',
                description='取消訂單',
                created_by=request.user
            )
        
        order.delete()
        messages.success(request, '訂單已取消')
        return redirect('group_buys:group_buy_detail', group_buy_id=order.group_buy.id)
    
    return render(request, 'orders/cancel_order.html', {'order': order})


def my_orders(request):
    """我的訂單列表 - 允許任何人查看（但需要驗證身份）"""
    # 如果用戶已登錄，顯示其訂單
    if request.user.is_authenticated:
        orders = Order.objects.filter(user=request.user).order_by('-created_at')
        
        # 分組訂單
        active_orders = orders.filter(group_buy__status='active')
        completed_orders = orders.filter(group_buy__status='closed')
        cancelled_orders = orders.filter(group_buy__status='cancelled')
        
        context = {
            'active_orders': active_orders,
            'completed_orders': completed_orders,
            'cancelled_orders': cancelled_orders,
            'is_authenticated': True,
        }
    else:
        # 未登錄用戶顯示提示信息
        context = {
            'active_orders': [],
            'completed_orders': [],
            'cancelled_orders': [],
            'is_authenticated': False,
            'message': '請登錄後查看您的訂單'
        }
    
    return render(request, 'orders/my_orders.html', context)


def order_detail(request, order_id):
    """訂單詳情 - 允許任何人查看"""
    order = get_object_or_404(Order, id=order_id)
    
    # 檢查權限（如果用戶已登錄）
    if request.user.is_authenticated:
        if order.user != request.user and order.group_buy.host != request.user:
            messages.error(request, '您沒有權限查看此訂單')
            return redirect('orders:my_orders')
    
    context = {
        'order': order,
        'can_edit': order.can_edit(request.user)[0] if request.user.is_authenticated else False,
        'can_cancel': order.can_cancel(request.user)[0] if request.user.is_authenticated else False,
    }
    
    return render(request, 'orders/order_detail.html', context)


def add_payment(request, order_id):
    """新增付款記錄 - 允許任何人新增（但需要驗證身份）"""
    order = get_object_or_404(Order, id=order_id)
    
    # 檢查權限（只有團購負責人或訂單擁有者可以新增付款）
    if order.group_buy.host != request.user and order.user != request.user:
        messages.error(request, '您沒有權限新增付款記錄')
        return redirect('orders:order_detail', order_id=order.id)
    
    if request.method == 'POST':
        form = PaymentForm(request.POST)
        if form.is_valid():
            payment = form.save(commit=False)
            payment.order = order
            # 如果用戶已登錄，設置創建者；否則設置為匿名用戶
            if request.user.is_authenticated:
                payment.created_by = request.user
            else:
                payment.created_by = None
                payment.anonymous_name = request.POST.get('anonymous_name', '匿名用戶')
            payment.save()
            
            messages.success(request, '付款記錄新增成功！')
            return redirect('orders:order_detail', order_id=order.id)
    else:
        form = PaymentForm()
    
    context = {
        'form': form,
        'order': order,
    }
    
    return render(request, 'orders/add_payment.html', context)


def order_stats(request, group_buy_id):
    """訂單統計 (AJAX) - 允許任何人查看"""
    group_buy = get_object_or_404(GroupBuy, id=group_buy_id)
    
    # 檢查權限（如果用戶已登錄且是團購負責人，顯示詳細統計）
    if request.user.is_authenticated and group_buy.host == request.user:
        # 團購負責人可以查看詳細統計
        orders = group_buy.orders.all()
        
        # 統計數據
        total_orders = orders.count()
        total_amount = sum(order.get_total_price() for order in orders)
        paid_orders = orders.filter(payment_status='paid').count()
        unpaid_orders = orders.filter(payment_status='unpaid').count()
        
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
                    'total_price': float(order.get_total_price())
                }
        
        data = {
            'total_orders': total_orders,
            'total_amount': float(total_amount),
            'paid_orders': paid_orders,
            'unpaid_orders': unpaid_orders,
            'meal_stats': meal_stats,
        }
    else:
        # 一般用戶只能查看基本統計
        orders = group_buy.orders.all()
        total_orders = orders.count()
        total_amount = sum(order.get_total_price() for order in orders)
        
        data = {
            'total_orders': total_orders,
            'total_amount': float(total_amount),
            'message': '登錄後可查看詳細統計'
        }
    
    return JsonResponse(data)
