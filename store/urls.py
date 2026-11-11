from  .import views
from django.urls import  path

urlpatterns=[
    path('',views.home),
    path('product/<slug:slug_field>/',views.productdetails),
    path('api/products/',views.products_api),
    path("cart/",views.cart),
    path("api/cart/",views.cart_api),
    path("register/",views.register_form),
    path("login/",views.login_form),
    path("logout/",views.logout_form),
    path("account/",views.account),
    path("myorders/",views.my_orders,name="my_orders"),
    path("myorders/<int:order_id>/",views.order_details,name="order_details"),
    path("myorder/<int:order_id>/payment/",views.start_payment,name="start_payment"),
    path("payment/callback/",views.payment_callback,name="payment_callback"),
    path("payment/<int:order_id>/cancel_order",views.cancel_order,name="cancel_order")
]
