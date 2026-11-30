
from decimal import Decimal

from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import UserCreationForm
from django.db import transaction
from django.shortcuts import render, redirect, get_object_or_404
from django.urls import reverse

from .models import UserProfile, FoodItem, Order, OrderItem


def home(request):
    return render(request, "canteen/home.html")


def register(request):
    if request.user.is_authenticated:
        return redirect("menu")

    if request.method == "POST":
        form = UserCreationForm(request.POST)
        role = request.POST.get("role", "")

        if role not in ("STUDENT", "TEACHER"):
            messages.error(request, "Please select Student or Teacher.")
        elif form.is_valid():
            user = form.save()
            UserProfile.objects.create(user=user, role=role)
            login(request, user)

            messages.success(request, "Registration successful!")
            return redirect("checkout")

    else:
        form = UserCreationForm()

    return render(request, "canteen/register.html", {"form": form})


def menu(request):
    foods = FoodItem.objects.filter(
        is_available=True
    ).order_by("category", "name")

    return render(request, "canteen/menu.html", {"foods": foods})


def add_to_cart(request, food_id):
    if request.method != "POST":
        return redirect("menu")

    food = get_object_or_404(
        FoodItem, id=food_id, is_available=True
    )

    cart = request.session.get("cart", {})
    key = str(food.id)

    try:
        current_quantity = int(cart.get(key, 0))
    except (ValueError, TypeError):
        current_quantity = 0

    if current_quantity >= 99:
        messages.warning(request, "Maximum quantity is 99 per item.")
    else:
        cart[key] = current_quantity + 1
        request.session["cart"] = cart
        messages.success(request, f"{food.name} added to your cart.")

    return redirect("menu")


def cart_view(request):
    cart = request.session.get("cart", {})
    foods = FoodItem.objects.filter(
        id__in=cart.keys(), is_available=True
    )

    items = []
    total = Decimal("0.00")

    for food in foods:
        try:
            quantity = int(cart.get(str(food.id), 0))
        except (ValueError, TypeError):
            quantity = 0

        if not 1 <= quantity <= 99:
            continue

        subtotal = food.price * quantity
        items.append({
            "food": food,
            "quantity": quantity,
            "subtotal": subtotal,
        })
        total += subtotal

    return render(
        request,
        "canteen/cart.html",
        {"items": items, "total": total},
    )


def update_cart(request, food_id):
    if request.method != "POST":
        return redirect("cart")

    cart = request.session.get("cart", {})
    key = str(food_id)

    if key in cart:
        try:
            quantity = int(request.POST.get("quantity", "1"))
        except (ValueError, TypeError):
            quantity = 1

        if quantity <= 0:
            cart.pop(key, None)
        else:
            cart[key] = min(quantity, 99)

    request.session["cart"] = cart
    return redirect("cart")


def checkout(request):
    if not request.user.is_authenticated:
        messages.info(
            request,
            "Please log in or register to proceed to checkout. "
            "Your cart items will be saved.",
        )
        return redirect(
            f"{reverse('login')}?next={reverse('checkout')}"
        )

    cart = request.session.get("cart", {})

    if not cart:
        messages.error(request, "Your cart is empty.")
        return redirect("menu")

    if request.method == "POST":
        order_type = request.POST.get("order_type")
        table_number = request.POST.get("table_number", "").strip()

        if order_type not in ("TAKEAWAY", "DINE_IN"):
            messages.error(request, "Please select a valid order type.")
            return redirect("checkout")

        if order_type == "DINE_IN":
            try:
                table_number = int(table_number)
                if not 1 <= table_number <= 100:
                    raise ValueError
            except (ValueError, TypeError):
                messages.error(
                    request, "Enter a valid table number (1–100)."
                )
                return redirect("checkout")
        else:
            table_number = None

        with transaction.atomic():
            foods = list(
                FoodItem.objects.select_for_update().filter(
                    id__in=cart.keys(),
                    is_available=True,
                )
            )

            quantities = {}

            for food in foods:
                try:
                    quantity = int(cart.get(str(food.id), 0))
                except (ValueError, TypeError):
                    quantity = 0

                if 1 <= quantity <= 99:
                    quantities[food.id] = quantity

            # Do not silently place a partial order.
            if len(quantities) != len(cart) or not quantities:
                messages.error(
                    request,
                    "Some cart items are unavailable or invalid. "
                    "Please review your cart.",
                )
                return redirect("cart")

            total = sum(
                (
                    food.price * quantities[food.id]
                    for food in foods
                ),
                Decimal("0.00"),
            )

            order = Order.objects.create(
                student=request.user,
                order_type=order_type,
                table_number=table_number,
                total_amount=total,
            )

            OrderItem.objects.bulk_create([
                OrderItem(
                    order=order,
                    food_item=food,
                    quantity=quantities[food.id],
                    price=food.price,
                )
                for food in foods
            ])

        request.session["cart"] = {}
        messages.success(
            request, f"Order #{order.id} placed successfully."
        )
        return redirect("my_orders")

    return render(request, "canteen/checkout.html")


@login_required
def my_orders(request):
    orders = (
        Order.objects.filter(student=request.user)
        .prefetch_related("items__food_item")
        .order_by("-created_at")
    )

    return render(
        request,
        "canteen/my_orders.html",
        {"orders": orders},
    )
