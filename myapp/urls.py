from django.urls import path
from myapp import views  

urlpatterns = [
    # 🚀 Main Pages
    path('', views.index, name='index'),
    path('men/', views.men, name='men'),
    path('women/', views.women, name='women'),
    path('kids/', views.kids, name='kids'),
    path('about/', views.about, name='about'),
    path('products/', views.products, name='products'),
    path('contact/', views.contact, name='contact'),

    # 🚀 User Authentication
    path('register/', views.register, name='register'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('forgot-password/', views.forgot_view, name='forgot_password'),

    # 🚀 Profile (requires login)
    path('profile/', views.profile, name='profile'),

    # 🛒 Cart Management
    path('cart/', views.cart, name='cart'),
    path('add-to-cart/', views.add_to_cart, name='add_to_cart'),
    path('remove-from-cart/', views.remove_from_cart, name='remove_from_cart'),
    path('update-cart/', views.update_cart_quantity, name='update_cart'),

    # 🛍️ Checkout & Payment
    path('checkout/', views.checkout, name='checkout'),
    path('payment/', views.payment_page, name='payment_page'),  
    path('place_order/', views.place_order, name='place_order'),
    path('order-success/', views.order_success, name='order_success'),

    # 📦 Orders
    path('my-orders/', views.my_orders, name='my_orders'),
    path('download_invoice/<int:order_id>/', views.download_invoice, name='download_invoice'),
    
]
