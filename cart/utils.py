from .models import Cart, CartItem

def get_or_create_cart(request):
    """
    Retrieves the active cart for the session or user.
    If no cart exists, creates one and returns it.
    """
    if request.user.is_authenticated:
        cart, created = Cart.objects.get_or_create(user=request.user)
        return cart
    else:
        if not request.session.session_key:
            request.session.create()
        session_key = request.session.session_key
        cart, created = Cart.objects.get_or_create(session_key=session_key)
        return cart


def merge_carts(request, user, guest_session_key):
    """
    Merges items from an anonymous guest cart into the logged-in user's database cart.
    If a product already exists in the user's cart, increments its quantity.
    """
    if not guest_session_key:
        return

    try:
        guest_cart = Cart.objects.get(session_key=guest_session_key)
    except Cart.DoesNotExist:
        return

    # Fetch or create the user's active database cart
    user_cart, created = Cart.objects.get_or_create(user=user)

    # Merge items
    for item in guest_cart.items.all():
        user_item, item_created = CartItem.objects.get_or_create(
            cart=user_cart,
            product=item.product,
            defaults={'quantity': item.quantity}
        )
        if not item_created:
            user_item.quantity += item.quantity
            user_item.save()

    # Delete the guest cart to clean up the database
    guest_cart.delete()
