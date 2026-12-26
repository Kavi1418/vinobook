from django.contrib.auth import authenticate
from django.contrib.auth.models import User
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError
from django.db import transaction
from rest_framework.authtoken.models import Token
from rest_framework.decorators import api_view
from rest_framework.response import Response
from .models import Item, Restaurant, Order, OrderItem

def fail(msg, code=400):
    return Response({"error": msg}, status=code)

def session(user):
    return Response({"username": user.username, "token": Token.objects.get_or_create(user=user)[0].key})

@api_view(["POST"])
def register(request):
    name = str(request.data.get("username", "")).strip()
    password = str(request.data.get("password", ""))
    if not name or len(name) > 150:
        return fail("Enter a username (up to 150 characters).")
    if User.objects.filter(username__iexact=name).exists():
        return fail("That username is taken.")
    try:
        validate_password(password)
    except ValidationError as e:
        return fail(" ".join(e.messages))
    return session(User.objects.create_user(name, password=password))

@api_view(["POST"])
def login(request):
    user = authenticate(username=request.data.get("username"), password=request.data.get("password"))
    return session(user) if user else fail("Wrong username or password.")

def item_json(i):
    return {"id": i.id, "name": i.name, "description": i.description, "price": float(i.price), "image": i.image_url}

@api_view(["GET"])
def catalog(request):
    return Response({
        "products": [item_json(i) for i in Item.objects.filter(restaurant=None, available=True)],
        "restaurants": [{"id": r.id, "name": r.name, "address": r.address,
                         "menu": [item_json(i) for i in r.menu.filter(available=True)]}
                        for r in Restaurant.objects.all()],
    })

@api_view(["GET", "POST"])
def orders(request):
    if not request.user.is_authenticated:
        return fail("Log in first.", 401)
    if request.method == "GET":
        return Response([{"id": o.id, "total": float(o.total), "status": o.status,
                          "items": [f"{l.quantity} × {l.name}" for l in o.lines.all()]}
                         for o in Order.objects.filter(user=request.user).order_by("-id")])
    address = str(request.data.get("address", "")).strip()
    phone = str(request.data.get("phone", "")).strip()
    try:
        cart = {int(x["id"]): int(x["quantity"]) for x in request.data["items"]}
    except (KeyError, TypeError, ValueError):
        return fail("Invalid cart.")
    if not address or not 7 <= len(phone) <= 15:
        return fail("Enter a delivery address and a valid phone number.")
    if not cart or any(q < 1 or q > 50 for q in cart.values()):
        return fail("Quantities must be between 1 and 50.")
    items = list(Item.objects.filter(id__in=cart, available=True))
    if len(items) != len(cart):
        return fail("An item in your cart is no longer available. Remove it and try again.")
    with transaction.atomic():
        order = Order.objects.create(user=request.user, address=address, phone=phone,
                                     total=sum(i.price * cart[i.id] for i in items))
        OrderItem.objects.bulk_create(
            OrderItem(order=order, name=i.name, price=i.price, quantity=cart[i.id]) for i in items)
    return Response({"id": order.id}, status=201)
