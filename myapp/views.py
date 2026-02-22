from django.shortcuts import render, redirect
from django.contrib.auth.forms import UserCreationForm
from django.contrib import messages
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.models import User
from .models import Order, OrderItem
from myapp.models import Product, CartItem, Order
import json
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.contrib.auth.decorators import login_required





# 🚀 Render Pages
def index(request):
    return render(request, 'myapp/index.html')

def men(request):
    return render(request, 'myapp/men.html')

def women(request):
    return render(request, 'myapp/women.html')

def kids(request):
    return render(request, 'myapp/kids.html')

def about(request):
    return render(request, 'myapp/about.html')

def products(request):
    return render(request, 'myapp/products.html')

def contact(request):
    return render(request, 'myapp/contact.html')

# 🚀 User Authentication Views

def register(request):
    if request.method == 'POST':
        # Retrieve data from the form
        email = request.POST['email']
        password = request.POST['psw']
        password_repeat = request.POST['psw-repeat']
        
        # Check if the passwords match
        if password != password_repeat:
            messages.error(request, "Passwords do not match.")
            return redirect('register')

        # Check if the email is already registered
        if User.objects.filter(username=email).exists():
            messages.error(request, "This email is already registered. Please use a different one.")
            return redirect('register')

        # Create a new user using the email as the username
        user = User.objects.create_user(username=email, email=email, password=password)
        messages.success(request, "Your account has been created! You can now log in.")
        return redirect('login')  # Redirect to login page after successful registration
    
    return render(request, 'myapp/register.html')


def login_view(request):
    if request.method == 'POST':
        username = request.POST['username']
        password = request.POST['password']
        user = authenticate(request, username=username, password=password)

        if user is not None:
            login(request, user)
            messages.success(request, "You have logged in successfully!")
            return redirect('checkout')  
        else:
            messages.error(request, "Invalid credentials. Please try again.")

    return render(request, 'myapp/login.html')

@login_required
def profile(request):
    return render(request, 'myapp/profile.html')

def logout_view(request):
    logout(request)                # Log out the user
    request.session.flush()       # Clear all session data
    response = redirect('index')  # Redirect to homepage
    response['Cache-Control'] = 'no-cache, no-store, must-revalidate'
    response['Pragma'] = 'no-cache'
    response['Expires'] = '0'
    return response

def forgot_view(request):  
    return render(request, 'myapp/forgot_password.html')



# 🚀 Cart Management Views


def cart(request):
    """Render cart page with session-based cart data."""
    cart = request.session.get('cart', {})
    return render(request, 'myapp/cart.html', {'cart': cart})

@csrf_exempt
def add_to_cart(request):
    """Add product to session-based cart."""
    if request.method == 'POST':
        data = json.loads(request.body)
        product_id = data.get('product_id')
        product_name = data.get('product_name')
        product_price = float(data.get('product_price'))
        quantity = int(data.get('quantity', 1))

        cart = request.session.get('cart', {})

        if product_id in cart:
            cart[product_id]['quantity'] += quantity
        else:
            cart[product_id] = {
                'name': product_name,
                'price': product_price,
                'quantity': quantity
            }

        request.session['cart'] = cart  # Save cart to session
        request.session.modified = True  # ✅ Ensure session updates
        return JsonResponse({'success': True, 'message': f'{product_name} added to cart!', 'cart': cart})

    return JsonResponse({'success': False, 'error': 'Invalid request'}, status=400)

@csrf_exempt
def remove_from_cart(request):
    """Remove product from session-based cart."""
    if request.method == 'POST':
        data = json.loads(request.body)
        product_id = data.get('product_id')

        cart = request.session.get('cart', {})
        if product_id in cart:
            del cart[product_id]
            request.session['cart'] = cart
            request.session.modified = True  # ✅ Ensure session updates
            return JsonResponse({'success': True, 'message': 'Product removed from cart!', 'cart': cart})

    return JsonResponse({'success': False, 'error': 'Invalid request'}, status=400)

@csrf_exempt
def update_cart_quantity(request):
    """Update the quantity of an item in the cart."""
    if request.method == 'POST':
        data = json.loads(request.body)
        product_id = data.get('product_id')
        new_quantity = int(data.get('quantity'))

        cart = request.session.get('cart', {})
        if product_id in cart:
            cart[product_id]['quantity'] = max(1, new_quantity)  # ✅ Prevent zero quantity
            request.session['cart'] = cart
            request.session.modified = True  # ✅ Ensure session updates
            return JsonResponse({'success': True, 'message': 'Cart updated!', 'cart': cart})

    return JsonResponse({'success': False, 'error': 'Invalid request'}, status=400)


# 🚀 Checkout View
def checkout(request):
    """Proceed to checkout if logged in, otherwise redirect to login."""
    if not request.user.is_authenticated:
        return redirect('login')  # Redirect to login if not logged in

    cart = request.session.get('cart', {})
    if not cart:
        return redirect('cart')  # Redirect back to cart if empty

    # Calculate the total price of the cart
    total_price = sum(item['price'] * item['quantity'] for item in cart.values())

    return render(request, 'myapp/checkout.html', {'cart': cart, 'total_price': total_price})



def payment_page(request):
    """Dummy payment page"""
    if request.method == 'POST':
        return render(request, 'myapp/payment.html')

    return redirect('checkout')  # Redirect back if accessed incorrectly






from .models import Order, OrderItem

def place_order(request):
    if request.method == 'POST':
        cart = request.session.get('cart', {})
        
        if not cart:
            return redirect('cart')

        total_price = 0
        for key, item in cart.items():
            total_price += item['price'] * item['quantity']

        order = Order.objects.create(
            user=request.user,
            total_price=total_price,
            payment_status='Paid'
        )

        for key, item in cart.items():
            OrderItem.objects.create(
                order=order,
                product_name=item['name'],
                price=item['price'],
                quantity=item['quantity']
            )

        # Empty the cart
        request.session['cart'] = {}

        # 🔥 Fetch order items related to this order
        order_items = OrderItem.objects.filter(order=order)

        # ✨ Create a new list with subtotal
        order_items_with_subtotal = []
        for item in order_items:
            subtotal = item.price * item.quantity
            order_items_with_subtotal.append({
                'product_name': item.product_name,
                'price': item.price,
                'quantity': item.quantity,
                'subtotal': subtotal,
            })

        # Pass both order and order_items_with_subtotal to template
        return render(request, 'myapp/order_success.html', {
            'order': order,
            'order_items': order_items_with_subtotal
        })

    else:
        return redirect('cart')



def order_success(request):
    order = request.session.get('order')
    if not order:
        return redirect('index')  # No order found, redirect to homepage

    return render(request, 'myapp/order_success.html', {'order': order})



def my_orders(request):
    # Assuming orders are linked to users; adjust according to your model
    user_orders = Order.objects.filter(user=request.user).order_by('-created_at')  
    return render(request, 'myapp/my_orders.html', {'orders': user_orders})










# ---------------------------------------------


# views.py
from django.template.loader import render_to_string
from django.http import HttpResponse
import pdfkit
from .models import Order

def download_invoice(request, order_id):
    # 1. Fetch order from database
    order_obj = Order.objects.get(id=order_id)

    order = {
        'id': order_obj.id,
        'customer_name': order_obj.user.get_full_name() if order_obj.user else 'Guest',
        'date': order_obj.created_at.strftime('%Y-%m-%d'),
        'total_amount': order_obj.total_price,
        'items': []
    }

    # 2. Fetch order items
    for item in order_obj.items.all():
        order['items'].append({
            'product_name': item.product_name,
            'quantity': item.quantity,
            'price': item.price,
            'subtotal': item.quantity * item.price,
        })

    # 3. Render HTML template
    html = render_to_string('myapp/invoice_template.html', {'order': order})

    # 4. Generate PDF
    pdf = pdfkit.from_string(html, False)

    # 5. Return response
    response = HttpResponse(pdf, content_type='application/pdf')
    response['Content-Disposition'] = f'inline; filename="invoice_{order_id}.pdf"'

    return response

