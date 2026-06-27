from django.urls import path
from . import views

app_name = 'orders'

urlpatterns = [
    path('checkout/', views.CheckoutView.as_view(), name='checkout'),
    path('', views.OrderHistoryView.as_view(), name='order_history'),
    path('<uuid:order_number>/', views.OrderDetailView.as_view(), name='order_detail'),
    path('<uuid:order_number>/success/', views.OrderSuccessView.as_view(), name='order_success'),
    path('<uuid:order_number>/cancel/', views.CancelOrderView.as_view(), name='order_cancel'),
]
