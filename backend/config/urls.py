from django.contrib import admin
from django.urls import path
from shop import views
urlpatterns = [
    path("admin/", admin.site.urls),
    path("api/register/", views.register),
    path("api/login/", views.login),
    path("api/catalog/", views.catalog),
    path("api/orders/", views.orders),
]
