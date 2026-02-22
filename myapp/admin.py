from django.contrib import admin
from .models import Product, CartItem, Order, OrderItem

# Inline for showing OrderItems inside Order
class OrderItemInline(admin.TabularInline):
    model = OrderItem
    extra = 1  # Number of extra blank rows

# Admin for Order
@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ('id', 'user', 'total_price', 'payment_status', 'created_at')
    list_filter = ('payment_status', 'created_at')
    search_fields = ('user__username', 'payment_status')
    inlines = [OrderItemInline]  # Add Order Items inside Order admin page

# Simple registration for other models
@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ('id', 'name', 'price')

@admin.register(CartItem)
class CartItemAdmin(admin.ModelAdmin):
    list_display = ('id', 'user', 'product', 'quantity')

@admin.register(OrderItem)
class OrderItemAdmin(admin.ModelAdmin):
    list_display = ('id', 'order', 'product_name', 'price', 'quantity')

