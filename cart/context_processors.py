from .utils import get_or_create_cart

def cart_context(request):
    """
    Exposes the active shopping cart item count globally to all templates.
    Used to display the cart quantity bubble in the navigation bar.
    """
    try:
        cart = get_or_create_cart(request)
        return {'cart_count': cart.total_quantity}
    except Exception:
        return {'cart_count': 0}
