from django.urls import path
from . import views

urlpatterns = [
    path("<int:user_id>/addItem/", views.add_item_to_cart, name="add_item_to_cart"),
    path("<int:user_id>/removeItem/", views.remove_item_from_cart, name="remove_item_from_cart"),
    path("<int:user_id>/viewCart/", views.view_cart, name="view_cart"),
    path("<int:user_id>/checkout/", views.checkout, name="checkout"),
]       