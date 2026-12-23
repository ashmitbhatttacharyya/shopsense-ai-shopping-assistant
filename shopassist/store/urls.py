from django.contrib.auth import views as auth
from django.urls import path
from . import views

urlpatterns = [
    path("", views.home, name="home"),
    path("product/<int:pk>/", views.product, name="product"),
    path("product/<int:pk>/review/", views.review, name="review"),
    path("chat/", views.chat, name="chat"),
    path("cart/", views.cart_view, name="cart"),
    path("cart/add/<int:pid>/", views.add_to_cart, name="add_to_cart"),
    path("cart/update/<int:pid>/", views.cart_update, name="cart_update"),
    path("order/place/", views.place_order, name="place_order"),
    path("orders/", views.orders, name="orders"),
    path("panel/", views.panel, name="panel"),
    path("login/", auth.LoginView.as_view(template_name="store/login.html"), name="login"),
    path("logout/", auth.LogoutView.as_view(), name="logout"),
    path("register/", views.register, name="register"),
]
