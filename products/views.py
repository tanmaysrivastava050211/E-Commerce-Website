from django.shortcuts import render, get_object_or_404
from django.views import View
from django.db.models import Q, Min, Max
from django.core.paginator import Paginator, EmptyPage, PageNotAnInteger

from .models import Category, Product

class HomeView(View):
    """
    Serves the landing page of the website.
    Displays a promotional hero banner, featured categories, and featured products.
    """
    def get(self, request):
        categories = Category.objects.all()[:5]
        featured_products = Product.objects.filter(is_active=True, is_featured=True)[:8]
        
        context = {
            'categories': categories,
            'featured_products': featured_products,
        }
        return render(request, 'home/index.html', context)


class ProductListView(View):
    """
    Handles displaying the product catalog.
    Supports:
    - Search by name/description (?q=...)
    - Filter by URL category slug (/products/category/<slug>/)
    - Filter by multi-select category checkboxes (?category=slug1&category=slug2)
    - Filter by price range slider (?min_price=100&max_price=5000)
    - Sort by price (asc/desc), newest, and featured status
    - Pagination (12 items per page) with query parameter preservation
    """
    def get(self, request, category_slug=None):
        products = Product.objects.filter(is_active=True)
        categories = Category.objects.all()

        # Gather price bounds for slider defaults
        price_bounds = Product.objects.filter(is_active=True).aggregate(
            min_price=Min('price'),
            max_price=Max('price')
        )
        min_price_bound = float(price_bounds['min_price'] or 0)
        max_price_bound = float(price_bounds['max_price'] or 10000)

        # Retrieve filter parameters
        search_query = request.GET.get('q', '').strip()
        selected_categories = request.GET.getlist('category')
        min_price_param = request.GET.get('min_price')
        max_price_param = request.GET.get('max_price')
        sort_by = request.GET.get('sort', 'featured')

        # 1. Category filter (via URL or sidebar checkboxes)
        active_category = None
        if category_slug:
            active_category = get_object_or_404(Category, slug=category_slug)
            products = products.filter(category=active_category)
            selected_categories = [active_category.slug]
        elif selected_categories:
            products = products.filter(category__slug__in=selected_categories)

        # 2. Search query filter
        if search_query:
            products = products.filter(
                Q(name__icontains=search_query) | 
                Q(description__icontains=search_query)
            )

        # 3. Price range filter
        current_min_price = min_price_bound
        current_max_price = max_price_bound

        if min_price_param:
            try:
                current_min_price = float(min_price_param)
                products = products.filter(price__gte=current_min_price)
            except ValueError:
                pass

        if max_price_param:
            try:
                current_max_price = float(max_price_param)
                products = products.filter(price__lte=current_max_price)
            except ValueError:
                pass

        # 4. Sorting
        if sort_by == 'price_asc':
            products = products.order_by('price')
        elif sort_by == 'price_desc':
            products = products.order_by('-price')
        elif sort_by == 'newest':
            products = products.order_by('-created_at')
        else:  # featured sorting (default)
            products = products.order_by('-is_featured', '-created_at')

        # Pagination: 12 products per page
        total_products_count = products.count()
        paginator = Paginator(products, 12)
        page_number = request.GET.get('page', 1)
        
        try:
            page_obj = paginator.page(page_number)
        except PageNotAnInteger:
            page_obj = paginator.page(1)
        except EmptyPage:
            page_obj = paginator.page(paginator.num_pages)

        # Calculate showing text details
        start_index = (page_obj.number - 1) * paginator.per_page + 1 if total_products_count > 0 else 0
        end_index = min(page_obj.number * paginator.per_page, total_products_count)

        # Build query string to preserve filter parameters in pagination links
        query_params = request.GET.copy()
        if 'page' in query_params:
            del query_params['page']
        query_string = query_params.urlencode()

        context = {
            'products': page_obj,
            'categories': categories,
            'active_category': active_category,
            'min_price_bound': min_price_bound,
            'max_price_bound': max_price_bound,
            'current_min_price': current_min_price,
            'current_max_price': current_max_price,
            'selected_categories': selected_categories,
            'search_query': search_query,
            'sort_by': sort_by,
            'total_products_count': total_products_count,
            'start_index': start_index,
            'end_index': end_index,
            'query_string': query_string,
        }
        return render(request, 'products/list.html', context)


class ProductDetailView(View):
    """
    Displays detail information of a specific product.
    Includes secondary product image thumbnails and links related items.
    """
    def get(self, request, slug):
        product = get_object_or_404(Product, slug=slug, is_active=True)
        gallery_images = product.images.all()
        related_products = Product.objects.filter(
            category=product.category, 
            is_active=True
        ).exclude(id=product.id)[:4]

        context = {
            'product': product,
            'gallery_images': gallery_images,
            'related_products': related_products,
        }
        return render(request, 'products/detail.html', context)
