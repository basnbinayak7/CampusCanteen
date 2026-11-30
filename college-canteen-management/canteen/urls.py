from django.urls import path
from django.contrib.auth import views as auth_views
from . import views
from .forms import CanteenLoginForm
urlpatterns = [
    path("", views.home, name="home"),

    path("register/", views.register, name="register"),

    path(
        "login/",
        auth_views.LoginView.as_view(
            template_name="canteen/login.html",
            authentication_form=CanteenLoginForm,
        ),
        name="login",
    ),

    path(
        "logout/",
        auth_views.LogoutView.as_view(),
        name="logout",
    ),

    path("menu/", views.menu, name="menu"),

    path("cart/", views.cart_view, name="cart"),

    path(
        "cart/add/<int:food_id>/",
        views.add_to_cart,
        name="add_to_cart",
    ),

    path(
        "cart/update/<int:food_id>/",
        views.update_cart,
        name="update_cart",
    ),

    path("checkout/", views.checkout, name="checkout"),

    path("my-orders/", views.my_orders, name="my_orders"),
]
