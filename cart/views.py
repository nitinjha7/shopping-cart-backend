from decimal import Decimal
from django.shortcuts import render
from django.http import JsonResponse
from django.shortcuts import get_object_or_404
from django.contrib.auth.models import User
from django.db import transaction

from cart.models import Item, Cart, CartItem, Order, OrderItem

def add_item_to_cart(request, user_id):
    if request.method != "POST":
        return JsonResponse({"error": "POST method required"}, status=405)
    
    if request.user.id != user_id:
        return JsonResponse({"error": "Unauthorized"}, status=403)
    
    user = get_object_or_404(User, id=user_id)
    item_id = request.POST.get("item_id")
    quantity = request.POST.get("quantity", 1)
    

    if not item_id:
        return JsonResponse({"error": "Item ID is required"}, status=400)
    
    if int(quantity) < 1:
        return JsonResponse({"error": "Quantity must be at least 1"}, status=400)

    item = get_object_or_404(Item, id=item_id)
    
    if item.stock < int(quantity):
        return JsonResponse({"error": "Not enough stock"}, status=400)
    
    cart, _ = Cart.objects.get_or_create(user=user)
    cart_item, created = CartItem.objects.get_or_create(cart=cart, item=item, defaults={"quantity": quantity})

    if not created:
        new_quantity = cart_item.quantity + int(quantity)
        if item.stock < new_quantity:
            return JsonResponse({"error": "Not enough stock"}, status=400)
        cart_item.quantity = new_quantity
        cart_item.save()
    
    return JsonResponse({"message": "Item added to cart"}, status=200)


def remove_item_from_cart(request, user_id):
    if request.method != "POST":
        return JsonResponse({"error": "POST method required"}, status=405)
    
    if request.user.id != user_id:
        return JsonResponse({"error": "Unauthorized"}, status=403)
    
    user = get_object_or_404(User, id=user_id)
    item_id = request.POST.get("item_id")

    if not item_id:
        return JsonResponse({"error": "Item ID is required"}, status=400)
    
    cart = Cart.objects.filter(user=user).first()
    if not cart:
        return JsonResponse({"error": "Cart not found"}, status=404)

    cart_item = CartItem.objects.filter(cart=cart, item_id=item_id).first()

    if not cart_item:
        return JsonResponse({"error": "Item not in cart"}, status=404)

    if cart_item.quantity > 1:
        cart_item.quantity -= 1
        cart_item.save()
    else:
        cart_item.delete()

    return JsonResponse({"message": "Item removed from cart"}, status=200)


def view_cart(request, user_id):
    if request.user.id != user_id:
        return JsonResponse({"error": "Unauthorized"}, status=403)
    
    user = get_object_or_404(User, id=user_id)
    cart = Cart.objects.filter(user=user).first()

    if not cart:
        return JsonResponse({"cart": [], "total": 0}, status=200)

    cart_items = []
    total = Decimal("0.00")

    for cart_item in cart.items.select_related("item"):
        item_total = cart_item.quantity * cart_item.item.price
        total += item_total
        cart_items.append({
            "item_id": cart_item.item.id,
            "name": cart_item.item.name,
            "price": str(cart_item.item.price),
            "quantity": cart_item.quantity,
            "total": str(item_total)
        })

    return JsonResponse({"cart": cart_items, "total": str(total)}, status=200)


@transaction.atomic
def checkout(request, user_id):
    if request.method != "POST":
        return JsonResponse({"error": "POST required"}, status=405)

    if request.user.id != user_id:
        return JsonResponse({"error": "Unauthorized"}, status=403)

    user = get_object_or_404(User, id=user_id)

    payment_info = request.POST.get("payment_info")
    if not payment_info:
        return JsonResponse({"error": "Payment info required"}, status=400)

    cart = get_object_or_404(
        Cart.objects.select_for_update(),
        user=user
    )

    if not cart.items.exists():
        return JsonResponse({"error": "Cart empty"}, status=400)

    total = Decimal("0.00")

    locked_items = []
    for ci in cart.items.all():
        item = Item.objects.select_for_update().get(id=ci.item.id)
        if item.stock < ci.quantity:
            return JsonResponse(
                {"error": f"{item.name} out of stock"},
                status=400
            )
        locked_items.append((ci, item))

    order = Order.objects.create(user=user, total_amount=0)

    for ci, item in locked_items:
        item.stock -= ci.quantity
        item.save()

        subtotal = item.price * ci.quantity
        total += subtotal

        OrderItem.objects.create(
            order=order,
            item=item,
            quantity=ci.quantity,
            price=item.price
        )

    order.total_amount = total
    order.status = "completed"
    order.save()

    cart.items.all().delete()

    return JsonResponse({
        "message": "Checkout successful",
        "order_id": order.id,
        "total": str(total)
    })
