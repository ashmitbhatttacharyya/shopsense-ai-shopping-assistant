from django.contrib import admin
from .models import Category, Product, Order, OrderItem, ChatLog, Review

@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ("title", "brand", "category", "price", "stock")
    list_filter = ("category",)
    search_fields = ("title", "brand")

@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ("id", "user", "total", "status", "ordered_on")
    list_editable = ("status",)

admin.site.register([Category, OrderItem, ChatLog, Review])
