import json
from django.shortcuts import render, get_object_or_404, redirect
from django.views import View
from django.http import JsonResponse
from django.contrib import messages
from django.views.decorators.csrf import csrf_exempt
from django.utils.decorators import method_decorator

from products.models import Product
from .models import Cart, CartItem
from .utils import get_or_create_cart

class CartView(View):
    """
    Renders the full shopping cart detail page.
    Calculates subtotal, shipping (free over ₹999, else flat ₹99),
    18% GST tax, and the final grand total.
    """
    def get(self, request):
        cart = get_or_create_cart(request)
        cart_items = cart.items.all()
        
        subtotal = cart.subtotal
        
        # Shipping: free over ₹999, otherwise ₹99
        subtotal_float = float(subtotal)
        if subtotal_float >= 999 or subtotal_float == 0:
            shipping = 0.00
            shortage = 0.00
            progress_percentage = 100
        else:
            shipping = 99.00
            shortage = 999.00 - subtotal_float
            progress_percentage = min(int((subtotal_float / 999.00) * 100), 100)
            
        # GST Tax: 18% of subtotal.
        tax = subtotal_float * 0.18
        total = subtotal_float + shipping + tax
        
        context = {
            'cart': cart,
            'cart_items': cart_items,
            'subtotal': subtotal,
            'shipping': shipping,
            'tax': tax,
            'total': total,
            'shortage': shortage,
            'progress_percentage': progress_percentage,
        }
        return render(request, 'cart/cart.html', context)


class AddToCartView(View):
    """
    AJAX endpoint to add products to the shopping cart.
    Accepts: POST with product_id and quantity.
    Returns: JSON response.
    """
    def post(self, request):
        # Support both form data and raw JSON parsing
        try:
            if request.content_type == 'application/json':
                data = json.loads(request.body)
            else:
                data = request.POST
                
            product_id = data.get('product_id')
            quantity = int(data.get('quantity', 1))
        except (ValueError, TypeError, json.JSONDecodeError):
            return JsonResponse({'success': False, 'message': 'Invalid input parameters.'}, status=400)
            
        if not product_id:
            return JsonResponse({'success': False, 'message': 'Product ID is required.'}, status=400)
            
        product = get_object_or_404(Product, id=product_id, is_active=True)
        cart = get_or_create_cart(request)
        
        # Check stock limits
        cart_item, created = CartItem.objects.get_or_create(
            cart=cart,
            product=product,
            defaults={'quantity': 0}
        )
        
        target_qty = cart_item.quantity + quantity
        if target_qty > product.stock:
            # Revert creation if newly created and out of stock
            if created:
                cart_item.delete()
            return JsonResponse({
                'success': False,
                'message': f'Cannot add item. Only {product.stock} units are left in stock, and you have {cart_item.quantity} in your cart.'
            }, status=400)
            
        cart_item.quantity = target_qty
        cart_item.save()
        
        item_total = cart_item.get_total_price()
        cart_total = cart.subtotal
        
        return JsonResponse({
            'success': True,
            'message': f"Added '{product.name}' to your cart.",
            'cart_count': cart.total_quantity,
            'item_total': f"₹{item_total:.2f}",
            'cart_total': f"₹{cart_total:.2f}"
        })


class UpdateCartItemView(View):
    """
    AJAX endpoint to update quantities of existing cart items.
    Accepts: POST with item_id and quantity.
    Returns: JSON response.
    """
    def post(self, request):
        try:
            if request.content_type == 'application/json':
                data = json.loads(request.body)
            else:
                data = request.POST
                
            item_id = data.get('item_id')
            quantity = int(data.get('quantity'))
        except (ValueError, TypeError, json.JSONDecodeError):
            return JsonResponse({'success': False, 'message': 'Invalid parameters.'}, status=400)
            
        cart = get_or_create_cart(request)
        cart_item = get_object_or_404(CartItem, id=item_id, cart=cart)
        
        if quantity <= 0:
            cart_item.delete()
            subtotal = cart.subtotal
            return JsonResponse({
                'success': True,
                'deleted': True,
                'cart_count': cart.total_quantity,
                'cart_total': f"₹{subtotal:.2f}",
                **self._calculate_pricing(subtotal)
            })
            
        # Ensure quantity is within product stock limits
        if quantity > cart_item.product.stock:
            return JsonResponse({
                'success': False,
                'message': f"Maximum available stock is {cart_item.product.stock} units."
            }, status=400)
            
        cart_item.quantity = quantity
        cart_item.save()
        
        subtotal = cart.subtotal
        item_total = cart_item.get_total_price()
        
        return JsonResponse({
            'success': True,
            'deleted': False,
            'cart_count': cart.total_quantity,
            'item_total': f"₹{item_total:.2f}",
            'cart_total': f"₹{subtotal:.2f}",
            **self._calculate_pricing(subtotal)
        })

    def _calculate_pricing(self, subtotal):
        """Helper to compute shipping, taxes, and final totals for JSON response updates."""
        if subtotal >= 999 or subtotal == 0:
            shipping = 0.00
        else:
            shipping = 99.00
            
        tax = float(subtotal) * 0.18
        total = float(subtotal) + shipping + tax
        
        return {
            'shipping': f"₹{shipping:.2f}",
            'tax': f"₹{tax:.2f}",
            'total': f"₹{total:.2f}"
        }


class RemoveCartItemView(View):
    """
    AJAX endpoint to remove products from the cart completely.
    Accepts: POST with item_id.
    Returns: JSON response.
    """
    def post(self, request):
        try:
            if request.content_type == 'application/json':
                data = json.loads(request.body)
            else:
                data = request.POST
                
            item_id = data.get('item_id')
        except json.JSONDecodeError:
            return JsonResponse({'success': False, 'message': 'Invalid request parameters.'}, status=400)
            
        cart = get_or_create_cart(request)
        cart_item = get_object_or_404(CartItem, id=item_id, cart=cart)
        cart_item.delete()
        
        subtotal = cart.subtotal
        
        if subtotal >= 999 or subtotal == 0:
            shipping = 0.00
        else:
            shipping = 99.00
            
        tax = float(subtotal) * 0.18
        total = float(subtotal) + shipping + tax
        
        return JsonResponse({
            'success': True,
            'cart_count': cart.total_quantity,
            'cart_total': f"₹{subtotal:.2f}",
            'shipping': f"₹{shipping:.2f}",
            'tax': f"₹{tax:.2f}",
            'total': f"₹{total:.2f}"
        })


class CartCountView(View):
    """
    GET endpoint to retrieve current cart count.
    Used for initializing navbar badges dynamically on page loads.
    """
    def get(self, request):
        cart = get_or_create_cart(request)
        return JsonResponse({'count': cart.total_quantity})
