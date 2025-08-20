from django.contrib import admin
from .models import Product, Order, OrderItem
@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ('id','name','price','stock','created_at')
    prepopulated_fields = {"slug": ("name",)}
@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ('id','full_name','total','status','created_at')
    readonly_fields = ('created_at',)
admin.site.register(OrderItem)
