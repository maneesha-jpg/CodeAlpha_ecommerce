from decimal import Decimal
from django.shortcuts import render, get_object_or_404, redirect
from django.urls import reverse
from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from .models import Product, Order, OrderItem
from .forms import CheckoutForm, RegisterForm
# shop/views.py

from django.shortcuts import render, get_object_or_404, redirect
from .models import Product

def product_list(request):
    query = request.GET.get('q')  # search query
    if query:
        products = Product.objects.filter(name__icontains=query)
    else:
        products = Product.objects.all()
    return render(request, 'shop/product_list.html', {'products': products})

def _get_cart(request):
    return request.session.get('cart', {})
def _save_cart(request, cart):
    request.session['cart'] = cart
    request.session.modified = True
def _cart_items(cart):
    items = []
    subtotal = Decimal('0.00')
    for pid, qty in cart.items():
        try:
            product = Product.objects.get(id=int(pid))
        except Product.DoesNotExist:
            continue
        qty = int(qty)
        line = product.price * qty
        items.append({'product': product, 'qty': qty, 'line_total': line})
        subtotal += line
    return items, subtotal
def home(request):
    products = Product.objects.all().order_by('-created_at')
    return render(request, 'store/home.html', {'products': products})
def product_detail(request, slug):
    product = get_object_or_404(Product, slug=slug)
    return render(request, 'store/product_detail.html', {'product': product})
def add_to_cart(request, product_id):
    if request.method == 'POST':
        qty = int(request.POST.get('qty', 1))
    else:
        qty = 1
    cart = _get_cart(request)
    pid = str(product_id)
    cart[pid] = cart.get(pid, 0) + qty
    _save_cart(request, cart)
    messages.success(request, 'Added to cart.')
    return redirect(request.META.get('HTTP_REFERER', '/'))
def cart_view(request):
    cart = _get_cart(request)
    items, subtotal = _cart_items(cart)
    return render(request, 'store/cart.html', {'items': items, 'subtotal': subtotal})
def cart_update(request, product_id):
    if request.method == 'POST':
        qty = int(request.POST.get('qty', 0))
        cart = _get_cart(request)
        pid = str(product_id)
        if qty <= 0:
            cart.pop(pid, None)
        else:
            cart[pid] = qty
        _save_cart(request, cart)
    return redirect('store:cart')
def cart_remove(request, product_id):
    cart = _get_cart(request)
    cart.pop(str(product_id), None)
    _save_cart(request, cart)
    return redirect('store:cart')
@login_required
def checkout(request):
    cart = _get_cart(request)
    items, subtotal = _cart_items(cart)
    if not items:
        messages.info(request, "Your cart is empty.")
        return redirect('store:home')
    if request.method == 'POST':
        form = CheckoutForm(request.POST)
        if form.is_valid():
            data = form.cleaned_data
            order = Order.objects.create(
                user = request.user,
                full_name = data['full_name'],
                email = data['email'],
                address = data['address'],
                phone = data['phone'],
                total = subtotal,
                status = 'NEW'
            )
            for i in items:
                OrderItem.objects.create(
                    order = order,
                    product = i['product'],
                    quantity = i['qty'],
                    price = i['product'].price
                )
                if i['product'].stock >= i['qty']:
                    i['product'].stock -= i['qty']
                    i['product'].save()
            _save_cart(request, {})
            return redirect('store:order_success', order_id=order.id)
    else:
        form = CheckoutForm(initial={'full_name': request.user.username, 'email': request.user.email})
    return render(request, 'store/checkout.html', {'form': form, 'items': items, 'subtotal': subtotal})
def order_success(request, order_id):
    order = get_object_or_404(Order, id=order_id)
    return render(request, 'store/order_success.html', {'order': order})
def register_view(request):
    if request.method == 'POST':
        form = RegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, "Account created and logged in.")
            return redirect('store:home')
    else:
        form = RegisterForm()
    return render(request, 'store/register.html', {'form': form})
