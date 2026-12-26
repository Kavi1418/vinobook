from django.conf import settings
from django.db import models

class Restaurant(models.Model):
    name = models.CharField(max_length=100)
    address = models.CharField(max_length=200, blank=True)
    def __str__(self): return self.name

class Item(models.Model):
    """A shop product (no restaurant) or a restaurant menu dish."""
    restaurant = models.ForeignKey(Restaurant, null=True, blank=True, on_delete=models.CASCADE, related_name="menu")
    name = models.CharField(max_length=100)
    description = models.CharField(max_length=250, blank=True)
    price = models.DecimalField(max_digits=8, decimal_places=2)
    image_url = models.URLField(blank=True)
    available = models.BooleanField(default=True)
    def __str__(self): return self.name

class Order(models.Model):
    STATUS = [(s, s) for s in ("Placed", "Preparing", "Delivered", "Cancelled")]
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    address = models.TextField()
    phone = models.CharField(max_length=15)
    total = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    status = models.CharField(max_length=20, choices=STATUS, default="Placed")
    created = models.DateTimeField(auto_now_add=True)
    def __str__(self): return f"Order {self.pk} ({self.user})"

class OrderItem(models.Model):
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name="lines")
    name = models.CharField(max_length=100)  # copied so history survives item edits
    price = models.DecimalField(max_digits=8, decimal_places=2)
    quantity = models.PositiveIntegerField()
