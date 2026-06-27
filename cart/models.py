from django.db import models
from django.conf import settings
from products.models import Product

class Cart(models.Model):
    """
    Represents a shopping cart.
    Can be associated with a registered User (for logged-in customers)
    or a Session Key (for anonymous guests).
    """
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, 
        on_delete=models.CASCADE, 
        related_name='carts', 
        null=True, 
        blank=True
    )
    session_key = models.CharField(max_length=40, null=True, blank=True, db_index=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        if self.user:
            return f"Cart of User: {self.user.username}"
        return f"Guest Cart: {self.session_key}"

    @property
    def total_quantity(self):
        """Calculates the total number of items inside the cart."""
        return sum(item.quantity for item in self.items.all())

    @property
    def subtotal(self):
        """Calculates the sum of all item prices before shipping and taxes."""
        return sum(item.get_total_price() for item in self.items.all())


class CartItem(models.Model):
    """
    Represents a specific product and quantity added to a Cart.
    """
    cart = models.ForeignKey(Cart, on_delete=models.CASCADE, related_name='items')
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name='cart_items')
    quantity = models.PositiveIntegerField(default=1)
    added_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('cart', 'product')
        ordering = ('added_at',)

    def __str__(self):
        return f"{self.quantity} x {self.product.name} in Cart #{self.cart.id}"

    def get_total_price(self):
        """Returns the total cost for this line item based on current price."""
        return self.product.price * self.quantity
