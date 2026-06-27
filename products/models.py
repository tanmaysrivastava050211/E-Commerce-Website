from django.db import models
from django.urls import reverse

class Category(models.Model):
    """
    Represents product categories.
    Groups products into hierarchies (e.g. Electronics, Clothing).
    """
    name = models.CharField(max_length=100, unique=True)
    slug = models.SlugField(max_length=120, unique=True)
    description = models.TextField(blank=True)
    image = models.ImageField(upload_to='category_images/', blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name_plural = 'categories'
        ordering = ('name',)

    def __str__(self):
        return self.name

    def get_absolute_url(self):
        return reverse('products:category_products', kwargs={'category_slug': self.slug})


class Product(models.Model):
    """
    Represents an item available for purchase in the store.
    """
    category = models.ForeignKey(
        Category, 
        related_name='products', 
        on_delete=models.CASCADE,
        help_text="Product category link."
    )
    name = models.CharField(max_length=200)
    slug = models.SlugField(max_length=220)
    description = models.TextField()
    price = models.DecimalField(max_digits=10, decimal_places=2)
    compare_price = models.DecimalField(
        max_digits=10, 
        decimal_places=2, 
        blank=True, 
        null=True,
        help_text="Original price before discount (for strikethrough styling)."
    )
    stock = models.IntegerField(default=0)
    image = models.ImageField(upload_to='product_images/')
    is_active = models.BooleanField(default=True)
    is_featured = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ('-created_at',)
        indexes = [
            models.Index(fields=['slug']),
            models.Index(fields=['category']),
            models.Index(fields=['is_active']),
            models.Index(fields=['is_featured']),
        ]

    def __str__(self):
        return self.name

    def get_absolute_url(self):
        return reverse('products:product_detail', kwargs={'slug': self.slug})

    @property
    def is_in_stock(self):
        return self.stock > 0

    @property
    def discount_percent(self):
        if self.compare_price and self.compare_price > self.price:
            discount = ((self.compare_price - self.price) / self.compare_price) * 100
            return round(discount)
        return 0


class ProductImage(models.Model):
    """
    Enables multiple gallery images per product.
    """
    product = models.ForeignKey(
        Product, 
        related_name='images', 
        on_delete=models.CASCADE,
        help_text="Product association."
    )
    image = models.ImageField(upload_to='product_gallery/')
    alt_text = models.CharField(
        max_length=200, 
        blank=True,
        help_text="Alternative text for accessible image rendering."
    )

    def __str__(self):
        return f"Gallery image for: {self.product.name}"
