from shop.models import Restaurant, Item
for n, p, d in [("Cotton tote bag", 249, "Reusable carry bag"), ("Steel water bottle", 499, "750 ml")]:
    Item.objects.get_or_create(name=n, restaurant=None, defaults={"price": p, "description": d})
r, _ = Restaurant.objects.get_or_create(name="Green Leaf Kitchen", defaults={"address": "12 Market Road"})
for n, p, d in [("Masala dosa", 90, "With chutney and sambar"), ("Veg biryani", 160, "Served with raita")]:
    Item.objects.get_or_create(name=n, restaurant=r, defaults={"price": p, "description": d})
