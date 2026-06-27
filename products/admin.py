from django.contrib import admin
from .models import Category, Product, ProductImage

@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    """Admin configuration for Product Categories."""
    list_display = ('name', 'slug', 'created_at')
    prepopulated_fields = {'slug': ('name',)}
    search_fields = ('name',)
    ordering = ('name',)


class ProductImageInline(admin.TabularInline):
    """Enables uploading multiple gallery images directly inside the Product admin page."""
    model = ProductImage
    extra = 1


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    """Admin configuration for Product catalog items."""
    list_display = (
        'name', 'category', 'price', 'compare_price', 
        'stock', 'is_active', 'is_featured', 'updated_at'
    )
    list_filter = ('is_active', 'is_featured', 'category', 'created_at')
    search_fields = ('name', 'description')
    prepopulated_fields = {'slug': ('name',)}
    inlines = [ProductImageInline]
    ordering = ('-created_at',)
