from django.contrib import admin
from .models import Restaurant, Item, Order, OrderItem

admin.site.register(Restaurant)

@admin.register(Item)
class ItemAdmin(admin.ModelAdmin):
    list_display = ("name", "restaurant", "price", "available")
    list_filter = ("restaurant", "available")
    search_fields = ("name",)

class Lines(admin.TabularInline):
    model = OrderItem
    extra = 0

@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ("id", "user", "total", "status", "created")
    list_filter = ("status",)
    inlines = [Lines]
