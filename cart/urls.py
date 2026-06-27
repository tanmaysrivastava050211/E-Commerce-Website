from django.urls import path
from . import views

app_name = 'cart'

urlpatterns = [
    path('', views.CartView.as_view(), name='cart_detail'),
    path('add/', views.AddToCartView.as_view(), name='cart_add'),
    path('update/', views.UpdateCartItemView.as_view(), name='cart_update'),
    path('remove/', views.RemoveCartItemView.as_view(), name='cart_remove'),
    path('count/', views.CartCountView.as_view(), name='cart_count'),
]
