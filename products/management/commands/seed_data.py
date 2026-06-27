import io
import random
import urllib.request
from django.core.management.base import BaseCommand
from django.core.files.base import ContentFile
from django.db import transaction
from django.contrib.auth import get_user_model
from PIL import Image, ImageDraw

from products.models import Category, Product, ProductImage

CustomUser = get_user_model()

class Command(BaseCommand):
    help = 'Seeds categories, 30 products with real images from Unsplash (fallback to Pillow), and test users.'

    # Curated, highly stable Unsplash image URLs
    UNSPLASH_MAP = {
        # Categories
        'category_electronics': 'https://images.unsplash.com/photo-1498049794561-7780e7231661?q=80&w=800',
        'category_clothing': 'https://images.unsplash.com/photo-1489987707025-afc232f7ea0f?q=80&w=800',
        'category_books': 'https://images.unsplash.com/photo-1524995997946-a1c2e315a42f?q=80&w=800',
        'category_home-kitchen': 'https://images.unsplash.com/photo-1556911220-e15b29be8c8f?q=80&w=800',
        'category_sports': 'https://images.unsplash.com/photo-1517649763962-0c623066013b?q=80&w=800',

        # Electronics
        'smartphone-pro-max': 'https://images.unsplash.com/photo-1511707171634-5f897ff02aa9?q=80&w=800',
        'wireless-noise-headphones': 'https://images.unsplash.com/photo-1505740420928-5e560c06d30e?q=80&w=800',
        'smart-watch-series-8': 'https://images.unsplash.com/photo-1523275335684-37898b6baf30?q=80&w=800',
        'portable-bluetooth-speaker': 'https://images.unsplash.com/photo-1545454675-3531b543be5d?q=80&w=800',
        'dual-band-wi-fi-router': 'https://images.unsplash.com/photo-1544197150-b99a580bb7a8?q=80&w=800',
        'mechanical-gaming-keyboard': 'https://images.unsplash.com/photo-1587829741301-dc798b83add3?q=80&w=800',

        # Clothing
        'premium-cotton-t-shirt': 'https://images.unsplash.com/photo-1521572267360-ee0c2909d518?q=80&w=800',
        'slim-fit-denim-jeans': 'https://images.unsplash.com/photo-1542272604-787c3835535d?q=80&w=800',
        'classic-leather-jacket': 'https://images.unsplash.com/photo-1551028719-00167b16eac5?q=80&w=800',
        'athletic-running-shoes': 'https://images.unsplash.com/photo-1491553895911-0055eca6402d?q=80&w=800',
        'winter-knitted-beanie': 'https://images.unsplash.com/photo-1576871337632-b9aef4c17ab9?q=80&w=800',
        'casual-cargo-shorts': 'https://images.unsplash.com/photo-1591195853828-11db59a44f6b?q=80&w=800',

        # Books
        'science-fiction-the-cosmos': 'https://images.unsplash.com/photo-1451187580459-43490279c0fa?q=80&w=800',
        'biography-of-great-thinkers': 'https://images.unsplash.com/photo-1544716278-ca5e3f4abd8c?q=80&w=800',
        'learn-python-in-30-days': 'https://images.unsplash.com/photo-1526374965328-7f61d4dc18c5?q=80&w=800',
        'gourmet-cooking-recipes': 'https://images.unsplash.com/photo-1506084868230-bb9d95c24759?q=80&w=800',
        'mystery-silent-passenger': 'https://images.unsplash.com/photo-1512820790803-83ca734da794?q=80&w=800',
        'financial-independence-guide': 'https://images.unsplash.com/photo-1579621970563-ebec7560ff3e?q=80&w=800',

        # Home & Kitchen
        'digital-air-fryer-xl': 'https://images.unsplash.com/photo-1621972750749-0fbb1abb7736?q=80&w=800',
        'multi-speed-blender': 'https://images.unsplash.com/photo-1556911220-e15b29be8c8f?q=80&w=800',
        'stainless-cookware-set-10pc': 'https://images.unsplash.com/photo-1599940824399-b87987ceb72a?q=80&w=800',
        'memory-foam-sleep-pillow': 'https://images.unsplash.com/photo-1631679706909-1844bbd07221?q=80&w=800',
        'electric-drip-coffee-maker': 'https://images.unsplash.com/photo-1495474472287-4d71bcdd2085?q=80&w=800',
        'ceramic-dinnerware-set': 'https://images.unsplash.com/photo-1589928708973-514d4520743b?q=80&w=800',

        # Sports
        'carbon-fiber-tennis-racket': 'https://images.unsplash.com/photo-1595435934249-5df7ed86e1c0?q=80&w=800',
        'yoga-mat-extra-thick': 'https://images.unsplash.com/photo-1601925260368-ae2f83cf8b7f?q=80&w=800',
        'adjustable-dumbbell-pair': 'https://images.unsplash.com/photo-1638536532686-d610adfc8e5c?q=80&w=800',
        'hiking-backpack-50l': 'https://images.unsplash.com/photo-1553062407-98eeb64c6a62?q=80&w=800',
        'thermal-stainless-steel-flask': 'https://images.unsplash.com/photo-1618354691373-d851c5c3a990?q=80&w=800',
        'professional-soccer-ball': 'https://images.unsplash.com/photo-1579952363873-27f3bade9f55?q=80&w=800',
    }

    # Backup generic gallery items
    GENERIC_GALLERY = [
        'https://images.unsplash.com/photo-1441986300917-64674bd600d8?q=80&w=600',
        'https://images.unsplash.com/photo-1542291026-7eec264c27ff?q=80&w=600',
        'https://images.unsplash.com/photo-1505740420928-5e560c06d30e?q=80&w=600',
        'https://images.unsplash.com/photo-1523275335684-37898b6baf30?q=80&w=600',
    ]

    def download_image_from_unsplash(self, url, file_name):
        """Downloads an image from Unsplash. Returns a ContentFile, or None if it fails."""
        try:
            req = urllib.request.Request(
                url, 
                headers={'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'}
            )
            # Increased timeout to 15 seconds to accommodate slower local networks
            with urllib.request.urlopen(req, timeout=15) as response:
                return ContentFile(response.read(), name=file_name)
        except Exception as e:
            self.stdout.write(self.style.WARNING(f"Could not download {url} (Error: {e}). Fallback to Pillow generator..."))
            return None

    def generate_pillow_image(self, category_name, product_name):
        """Generates a dummy image using Pillow with a solid background and custom text overlay."""
        img = Image.new('RGB', (800, 600), color=random.choice([
            (37, 99, 235),   # Blue
            (249, 115, 22),  # Orange
            (22, 163, 74),   # Green
            (220, 38, 38),   # Red
            (124, 58, 237),  # Purple
            (75, 85, 99)     # Gray
        ]))
        
        draw = ImageDraw.Draw(img)
        draw.rectangle([80, 60, 720, 540], outline=(255, 255, 255), width=4)
        draw.ellipse([300, 200, 500, 400], fill=(255, 255, 255, 128))
        
        buffer = io.BytesIO()
        img.save(buffer, format='JPEG')
        file_name = f"{category_name.lower().replace(' ', '_')}_{product_name.lower().replace(' ', '_')}.jpg"
        return ContentFile(buffer.getvalue(), name=file_name)

    def get_image(self, key, category_name, product_name):
        """Attempts to fetch from Unsplash first; falls back to Pillow generation."""
        url = self.UNSPLASH_MAP.get(key)
        file_name = f"{key}.jpg"
        
        if url:
            img_file = self.download_image_from_unsplash(url, file_name)
            if img_file:
                return img_file
                
        # If url fails or not in map, generate dynamic pillow image
        return self.generate_pillow_image(category_name, product_name)

    @transaction.atomic
    def handle(self, *args, **options):
        self.stdout.write('Clearing existing categories, products, and users...')
        ProductImage.objects.all().delete()
        Product.objects.all().delete()
        Category.objects.all().delete()
        
        # Do not delete superusers but delete test users
        CustomUser.objects.filter(username__in=['admin', 'user1', 'user2']).delete()

        self.stdout.write('Creating users...')
        # 1. Superuser
        admin = CustomUser.objects.create_superuser(
            username='admin',
            email='admin@test.com',
            password='admin123',
            phone_number='1234567890',
            address='Admin Headquarters, Suite 100'
        )
        self.stdout.write(self.style.SUCCESS('Superuser created: admin / admin123'))

        # 2. Test users
        user1 = CustomUser.objects.create_user(
            username='user1',
            email='user1@test.com',
            password='testpass123',
            phone_number='9876543210',
            address='123 Maple Street, Apt 4B, New Delhi, 110001'
        )
        user2 = CustomUser.objects.create_user(
            username='user2',
            email='user2@test.com',
            password='testpass123',
            phone_number='9876543211',
            address='456 Oak Avenue, Block C, Mumbai, 400001'
        )
        self.stdout.write(self.style.SUCCESS('Test users created: user1 / testpass123, user2 / testpass123'))

        self.stdout.write('Creating categories...')
        category_data = [
            {'name': 'Electronics', 'slug': 'electronics', 'desc': 'Gadgets, devices, and accessories.'},
            {'name': 'Clothing', 'slug': 'clothing', 'desc': 'Premium apparel and casual wear.'},
            {'name': 'Books', 'slug': 'books', 'desc': 'Educational resources, novels, and guides.'},
            {'name': 'Home & Kitchen', 'slug': 'home-kitchen', 'desc': 'Appliances, dinnerware, and comfort pillows.'},
            {'name': 'Sports', 'slug': 'sports', 'desc': 'Athletic gear, fitness equipment, and tracking tools.'}
        ]

        categories_dict = {}
        for c in category_data:
            cat = Category.objects.create(
                name=c['name'],
                slug=c['slug'],
                description=c['desc']
            )
            # Create a mock/real image for the category
            key = f"category_{c['slug']}"
            img_file = self.get_image(key, 'category', c['name'])
            cat.image.save(img_file.name, img_file, save=True)
            categories_dict[c['name']] = cat
            self.stdout.write(f"Category '{cat.name}' created.")

        self.stdout.write('Creating products...')
        product_seed_data = {
            'Electronics': [
                ('Smartphone Pro Max', '79999.00', '89999.00', 15, 'Next-generation flagship smartphone with a pro-grade camera system and ultra-fast performance.'),
                ('Wireless Noise Headphones', '14999.00', '19999.00', 20, 'Premium over-ear headphones with advanced active noise cancellation and 40-hour battery life.'),
                ('Smart Watch Series 8', '24999.00', '27999.00', 8, 'A smart fitness and health tracker featuring a larger display and crash detection capabilities.'),
                ('Portable Bluetooth Speaker', '4999.00', '6999.00', 3, 'Water-resistant outdoor speaker that offers deep bass and up to 12 hours of playback time.'),
                ('Dual-Band Wi-Fi Router', '2999.00', '3999.00', 25, 'High-speed gigabit internet router that covers up to 1500 sq ft for flawless home networking.'),
                ('Mechanical Gaming Keyboard', '6499.00', '7999.00', 12, 'Tactile RGB back-lit mechanical keyboard designed for precision controls and competitive gaming.')
            ],
            'Clothing': [
                ('Premium Cotton T-Shirt', '999.00', '1499.00', 50, '100% organic cotton basic crew-neck t-shirt with a modern tailored fit.'),
                ('Slim Fit Denim Jeans', '2499.00', '3499.00', 40, 'Classic blue slim fit jeans made from stretchable denim material for maximum daily comfort.'),
                ('Classic Leather Jacket', '5999.00', '7999.00', 10, 'A durable black leather jacket with asymmetrical zippers and quilted details.'),
                ('Athletic Running Shoes', '3999.00', '4999.00', 18, 'Lightweight and highly breathable running sneakers featuring shock-absorbing sole tech.'),
                ('Winter Knitted Beanie', '499.00', '799.00', 30, 'Cozy thermal knit winter cap designed to keep you warm in freezing climates.'),
                ('Casual Cargo Shorts', '1299.00', '1999.00', 22, 'Multi-pocket cotton cargo shorts, perfect for outdoor hiking or casual summer walks.')
            ],
            'Books': [
                ('Science Fiction: The Cosmos', '499.00', '699.00', 100, 'An epic space odyssey exploring the frontiers of the galaxy and human contact.'),
                ('Biography of Great Thinkers', '799.00', '999.00', 45, 'Inspiring life stories and philosophical insights of the world\'s most influential leaders.'),
                ('Learn Python in 30 Days', '999.00', '1299.00', 60, 'The ultimate step-by-step programming guide for absolute beginners to master Python.'),
                ('Gourmet Cooking Recipes', '1199.00', '1499.00', 20, 'Over 100 delicious and easy-to-follow culinary recipes from around the globe.'),
                ('Mystery: Silent Passenger', '399.00', '499.00', 80, 'A gripping psychological thriller that will keep you guessing until the very last page.'),
                ('Financial Independence Guide', '599.00', '799.00', 35, 'Practical strategies to save money, build smart investments, and achieve early retirement.')
            ],
            'Home & Kitchen': [
                ('Digital Air Fryer XL', '6999.00', '8999.00', 14, 'Healthy convection cooking using 85% less oil, featuring a spacious 5.8-quart basket.'),
                ('Multi-Speed Blender', '3499.00', '4499.00', 12, 'High-torque kitchen blender for making nutrient-packed smoothies and purees in seconds.'),
                ('Stainless Cookware Set (10pc)', '7999.00', '9999.00', 7, 'Heavy-duty tri-ply stainless steel pots and pans set for even heat distribution.'),
                ('Memory Foam Sleep Pillow', '1499.00', '1999.00', 2, 'Ergonomic neck support pillow filled with pressure-relieving cooling memory foam.'),
                ('Electric Drip Coffee Maker', '2499.00', '3499.00', 16, 'Programmable coffee brewer with automatic shutoff and a 12-cup glass carafe.'),
                ('Ceramic Dinnerware Set', '4500.00', '5999.00', 9, 'Minimalist 16-piece dinner set containing plates, bowls, and mugs for modern dining rooms.')
            ],
            'Sports': [
                ('Carbon Fiber Tennis Racket', '8999.00', '10999.00', 6, 'Ultralight weight carbon fiber tennis racket offering maximum control and power.'),
                ('Yoga Mat (Extra Thick)', '1299.00', '1799.00', 40, 'Non-slip textured exercise mat providing cushioning for joints during intense workouts.'),
                ('Adjustable Dumbbell Pair', '4999.00', '5999.00', 11, 'Smart dials dumbbell set allowing weight adjustment from 2kg to 20kg per dumbbell.'),
                ('Hiking Backpack (50L)', '2999.00', '3999.00', 15, 'Large water-resistant camping rucksack featuring ergonomic mesh back support.'),
                ('Thermal Stainless Steel Flask', '899.00', '1199.00', 28, 'Vacuum-insulated double-wall bottle that keeps drinks ice-cold for 24h or hot for 12h.'),
                ('Professional Soccer Ball', '1499.00', '1999.00', 20, 'Official size 5 match soccer ball constructed with durable hand-stitched synthetic panels.')
            ]
        }

        for category_name, products_list in product_seed_data.items():
            category = categories_dict[category_name]
            for p_name, price, comp_price, stock, desc in products_list:
                # Generate key based on slug
                slug_key = p_name.lower().replace(' ', '-').replace('&', 'and').replace('(', '').replace(')', '').replace(':', '')
                slug_key = slug_key.replace('--', '-').strip('-')
                
                # Check for duplicates or generate unique slug
                existing_slugs = Product.objects.filter(slug=slug_key).exists()
                slug = f"{slug_key}-{random.randint(1, 99)}" if existing_slugs else slug_key

                product = Product.objects.create(
                    category=category,
                    name=p_name,
                    slug=slug,
                    description=desc,
                    price=price,
                    compare_price=comp_price if comp_price else None,
                    stock=stock,
                    is_active=True,
                    is_featured=random.choice([True, False])
                )
                
                # Get main product image
                img_file = self.get_image(slug_key, category_name, p_name)
                product.image.save(img_file.name, img_file, save=True)
                
                # Add secondary gallery images
                for i in range(1, 3):
                    # Pull from backup generic array for gallery variety if online
                    gallery_url = random.choice(self.GENERIC_GALLERY)
                    gallery_name = f"{slug_key}_gallery_{i}.jpg"
                    
                    gallery_file = self.download_image_from_unsplash(gallery_url, gallery_name)
                    if not gallery_file:
                        gallery_file = self.generate_pillow_image(category_name, f"{p_name}_gallery_{i}")
                        
                    ProductImage.objects.create(
                        product=product,
                        image=gallery_file,
                        alt_text=f"Gallery photo {i} for {product.name}"
                    ).image.save(gallery_file.name, gallery_file, save=True)

                self.stdout.write(f"Product '{product.name}' seeded with real/mock photos.")

        self.stdout.write(self.style.SUCCESS('Successfully seeded database with real images!'))
