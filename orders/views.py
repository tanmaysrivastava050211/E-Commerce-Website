from django.shortcuts import render, redirect, get_object_or_404
from django.views import View
from django.contrib.auth.mixins import LoginRequiredMixin
from django.contrib import messages
from django.db import transaction
from django.core.paginator import Paginator, PageNotAnInteger, EmptyPage

from cart.utils import get_or_create_cart
from products.models import Product
from .models import Order, OrderItem, ShippingAddress

class CheckoutView(LoginRequiredMixin, View):
    """
    Manages the customer checkout process.
    - Validates cart contents.
    - Evaluates shipping addresses (saved or new).
    - Checks inventory stock availability.
    - Creates Order and OrderItems within a secure database transaction.
    - Decrements inventories and flushes the shopping cart.
    """
    def get(self, request):
        cart = get_or_create_cart(request)
        cart_items = cart.items.all()
        
        if not cart_items:
            messages.error(request, "Your cart is empty. Please add products before checking out.")
            return redirect('cart:cart_detail')
            
        # Pricing calculations
        subtotal = cart.subtotal
        subtotal_float = float(subtotal)
        
        if subtotal_float >= 999:
            shipping = 0.00
        else:
            shipping = 99.00
            
        tax = subtotal_float * 0.18
        total = subtotal_float + shipping + tax
        
        # Load user saved addresses
        saved_addresses = ShippingAddress.objects.filter(user=request.user)
        
        context = {
            'cart': cart,
            'cart_items': cart_items,
            'subtotal': subtotal,
            'shipping': shipping,
            'tax': tax,
            'total': total,
            'saved_addresses': saved_addresses,
        }
        return render(request, 'orders/checkout.html', context)

    def post(self, request):
        cart = get_or_create_cart(request)
        cart_items = cart.items.all()
        
        if not cart_items:
            messages.error(request, "Your cart is empty. Please add products before checking out.")
            return redirect('cart:cart_detail')
            
        # Determine address to use
        address_choice = request.POST.get('address_choice')
        address_text = ""
        
        if address_choice == 'saved':
            address_id = request.POST.get('saved_address')
            if not address_id:
                messages.error(request, "Please select one of your saved shipping addresses.")
                return redirect('orders:checkout')
            addr = get_object_or_404(ShippingAddress, id=address_id, user=request.user)
            address_text = addr.get_full_address_text()
        else:
            # Parse and validate new address details
            full_name = request.POST.get('full_name', '').strip()
            phone = request.POST.get('phone', '').strip()
            address_line1 = request.POST.get('address_line1', '').strip()
            address_line2 = request.POST.get('address_line2', '').strip()
            city = request.POST.get('city', '').strip()
            state = request.POST.get('state', '').strip()
            pincode = request.POST.get('pincode', '').strip()
            save_address = request.POST.get('save_address') == 'on'
            
            if not all([full_name, phone, address_line1, city, state, pincode]):
                messages.error(request, "Please fill in all the required address fields.")
                return redirect('orders:checkout')
                
            address_text = f"{full_name}\n{address_line1}"
            if address_line2:
                address_text += f", {address_line2}"
            address_text += f"\n{city}, {state} - {pincode}\nPhone: {phone}"
            
            # Save new address to profile if checked
            if save_address:
                ShippingAddress.objects.create(
                    user=request.user,
                    full_name=full_name,
                    phone=phone,
                    address_line1=address_line1,
                    address_line2=address_line2,
                    city=city,
                    state=state,
                    pincode=pincode,
                    is_default=(not ShippingAddress.objects.filter(user=request.user).exists())
                )

        payment_method = request.POST.get('payment_method', 'COD')
        if payment_method != 'COD':
            messages.error(request, "Only Cash on Delivery (COD) is supported at this moment.")
            return redirect('orders:checkout')

        # Calculations
        subtotal = cart.subtotal
        subtotal_float = float(subtotal)
        if subtotal_float >= 999:
            shipping = 0.00
        else:
            shipping = 99.00
        tax = subtotal_float * 0.18
        total = subtotal_float + shipping + tax

        # Execute checkout database creation atomically to prevent half-created structures
        try:
            with transaction.atomic():
                # Re-validate stock limits right before creating the order
                for item in cart_items:
                    if item.quantity > item.product.stock:
                        raise ValueError(f"Insufficient stock for '{item.product.name}'. Available: {item.product.stock} units.")

                # Create Order
                order = Order.objects.create(
                    user=request.user,
                    shipping_address=address_text,
                    billing_address=address_text,  # Assume billing is same as shipping
                    subtotal=subtotal,
                    shipping_cost=shipping,
                    tax=tax,
                    total=total,
                    payment_method=payment_method,
                    payment_status='PENDING' if payment_method == 'COD' else 'PAID'
                )

                # Create Order Items and update product stock
                for item in cart_items:
                    OrderItem.objects.create(
                        order=order,
                        product=item.product,
                        product_name=item.product.name,
                        product_price=item.product.price,
                        quantity=item.quantity
                    )
                    # Deduct from product stock
                    product = item.product
                    product.stock -= item.quantity
                    product.save()

                # Clear the cart items
                cart.items.all().delete()
                
            messages.success(request, "Thank you! Your order has been placed successfully.")
            return redirect('orders:order_success', order_number=order.order_number)
            
        except ValueError as err:
            messages.error(request, str(err))
            return redirect('cart:cart_detail')
        except Exception:
            messages.error(request, "An unexpected error occurred while placing your order. Please try again.")
            return redirect('orders:checkout')


class OrderSuccessView(LoginRequiredMixin, View):
    """
    Renders the order landing page once checkout completes successfully.
    """
    def get(self, request, order_number):
        order = get_object_or_404(Order, order_number=order_number, user=request.user)
        return render(request, 'orders/success.html', {'order': order})


class OrderHistoryView(LoginRequiredMixin, View):
    """
    Displays paginated history of customer orders.
    """
    def get(self, request):
        orders_list = Order.objects.filter(user=request.user).order_by('-created_at')
        
        paginator = Paginator(orders_list, 10)
        page_number = request.GET.get('page', 1)
        
        try:
            orders = paginator.page(page_number)
        except PageNotAnInteger:
            orders = paginator.page(1)
        except EmptyPage:
            orders = paginator.page(paginator.num_pages)
            
        return render(request, 'orders/list.html', {'orders': orders})


class OrderDetailView(LoginRequiredMixin, View):
    """
    Displays full details of a specific order, including tracking status stepper,
    order items list, billing details, and estimated delivery dates.
    """
    def get(self, request, order_number):
        order = get_object_or_404(Order, order_number=order_number, user=request.user)
        
        # Mapping statuses to step values for tracking line render
        status_steps = {
            'PENDING': 1,
            'CONFIRMED': 2,
            'SHIPPED': 3,
            'DELIVERED': 4,
            'CANCELLED': 0  # Special case (hidden timeline or highlighted cancellation)
        }
        current_step = status_steps.get(order.status, 1)
        
        context = {
            'order': order,
            'current_step': current_step,
        }
        return render(request, 'orders/detail.html', context)


class CancelOrderView(LoginRequiredMixin, View):
    """
    Enables users to cancel an order if status is currently PENDING.
    Restores product stocks.
    """
    def post(self, request, order_number):
        order = get_object_or_404(Order, order_number=order_number, user=request.user)
        
        if order.status != 'PENDING':
            messages.error(request, "Only pending orders can be cancelled.")
            return redirect('orders:order_detail', order_number=order.order_number)
            
        try:
            with transaction.atomic():
                order.status = 'CANCELLED'
                order.save()
                
                # Restore stock for each item
                for item in order.items.all():
                    if item.product:
                        product = item.product
                        product.stock += item.quantity
                        product.save()
                        
            messages.success(request, f"Order #{str(order.order_number)[:8]} has been cancelled, and item inventories restored.")
        except Exception:
            messages.error(request, "Failed to cancel the order. Please try again.")
            
        return redirect('orders:order_detail', order_number=order.order_number)
