# Nexus Market Platform

A complete, fully functional, production-ready e-commerce platform built from scratch using Python, Django, PostgreSQL, and custom premium CSS styling.

---

## Technical Stack

- **Frontend**: HTML5, custom responsive CSS3 styling (Inter font family, custom properties, animations), and Vanilla JavaScript (ES6+ with AJAX via Fetch API and `localStorage` caching).
- **Backend**: Python 3.11+, Django 4.2 (ORM, Auth system, Session manager), Django REST Framework.
- **Form Rendering**: Django Crispy Forms with Bootstrap 5 backend generation.
- **Image Processing**: Pillow (for gallery images, avatars, category banners).
- **Static Hosting & Server**: Whitenoise static server, Gunicorn-ready.
- **Database**: PostgreSQL 15 (using `psycopg2-binary` adapter), with a local development SQLite fallback.

---

## Directory Structure

```text
ecommerce/
├── manage.py
├── requirements.txt
├── .env                  (Ignored in git - local dev settings)
├── .env.example          (Environment template)
├── Procfile              (Gunicorn process config)
├── db.sqlite3            (Local SQLite file - generated on migrate)
├── media/                (User uploads: avatars, product photos)
├── static/               (Custom CSS/JS static assets)
│   ├── css/main.css
│   ├── js/main.js
│   ├── js/cart.js
│   ├── js/auth.js
│   └── js/product.js
├── templates/            (Global views)
│   ├── base.html
│   ├── 404.html
│   └── 500.html
├── accounts/             (User auth & profile dashboard app)
├── products/             (Catalog navigation & category app)
├── cart/                 (Shopping cart views & synchronization)
└── orders/               (Checkout forms & order history app)
```

---

## Setup & Running Locally

Follow these step-by-step instructions to configure and run the storefront on your local machine:

### 1. Clone & Navigate to Project Root
Open your terminal (Powershell on Windows) and navigate to the project directory:
```bash
cd "C:\Users\tanma\OneDrive\Desktop\Shreya miniprojet\E-Commerce Website"
```

### 2. Create and Activate Virtual Environment
Create a clean Python 3.11+ virtual environment:
```powershell
# Create venv
python -m venv venv

# Activate venv (Windows Powershell)
.\venv\Scripts\Activate.ps1

# Activate venv (macOS/Linux)
source venv/bin/activate
```

### 3. Install Python Package Requirements
Install all dependencies listed in the manifest file:
```bash
python -m pip install -r requirements.txt
```

### 4. Configure Environment Variables (`.env`)
The project reads configurations from a `.env` file at the root. We have created a default `.env` for you.
- **SQLite Fallback (Default)**: By default, the `DATABASE_URL` line is commented out in `.env`. The project will run out-of-the-box using a local SQLite database (`db.sqlite3`).
- **PostgreSQL 15 (Production)**: To use PostgreSQL, verify PostgreSQL is running on your machine, create a database named `ecommerce_db`, and uncomment the `DATABASE_URL` line inside `.env`:
  ```ini
  SECRET_KEY=django-insecure-local-dev-key-73n12089sn102hds01h
  DEBUG=True
  ALLOWED_HOSTS=localhost,127.0.0.1
  DATABASE_URL=postgres://postgres:yourpassword@localhost:5432/ecommerce_db
  ```

### 5. Generate and Run Database Migrations
Create database schemas and tables:
```bash
python manage.py makemigrations
python manage.py migrate
```

### 6. Run Database Seeding
Seed the database with sample data. This will create:
- **5 Categories** (Electronics, Clothing, Books, Home & Kitchen, Sports)
- **30 Products** across all categories with realistic titles, prices, descriptions, and mock images generated programmatically using `Pillow`.
- **1 Superuser Account** for admin dashboard management.
- **2 Test Accounts** for standard customer login testing.

Run:
```bash
python manage.py seed_data
```

### 7. Run the Development Server
Start the local server:
```bash
python manage.py runserver
```

Open your browser and navigate to: [http://127.0.0.1:8000/](http://127.0.0.1:8000/)

---

## Test Credentials

### Administrator Dashboard
- **URL**: [http://127.0.0.1:8000/admin/](http://127.0.0.1:8000/admin/)
- **Username**: `admin`
- **Password**: `admin123`

### Test Customer Accounts
- **Account 1**:
  - **Username/Email**: `user1` / `user1@test.com`
  - **Password**: `testpass123`
- **Account 2**:
  - **Username/Email**: `user2` / `user2@test.com`
  - **Password**: `testpass123`

---

## E-Commerce Flow Verification Guide

To verify all components function seamlessly, execute the following flows:

1. **Browsing Catalog**: Open [http://127.0.0.1:8000/products/](http://127.0.0.1:8000/products/). Test the price range sliders, select category checkboxes, and select sorting options. Search using the search bar (e.g. searching "Watch" or "Phone").
2. **Anonymous Guest Shopping Cart**:
   - Go to a product detail page, select a quantity, and click **Add to Cart**. You should see a success toast notification and the navbar count bubble incrementing.
   - Go to `/cart/`. Adjust quantities using the stepper (+/-) and verify that subtotals, tax, shipping costs (free over ₹999), and grand totals update via AJAX without reloading the page.
3. **Register/Login Integration & Cart Merging**:
   - Proceed to checkout from the cart. Since checkout requires login, you will be redirected to `/accounts/login/`.
   - Click the link to register a new account or sign in as `user1` (Password: `testpass123`).
   - Notice that upon login, your guest cart items are merged into your database profile cart.
4. **Checkout and Order Success**:
   - Proceed to `/orders/checkout/`.
   - **Step 1**: Select your default saved shipping address or enter a new address (with "Save this address" checked).
   - **Step 2**: Review the items, address summary, and price calculations.
   - **Step 3**: Select Payment (Cash on Delivery) and click **Place Order**.
   - You will be redirected to the order success page showing a checkmark animation, a UUID order number, and summary billing invoices.
5. **Order Detail Tracking & Cancellation**:
   - Click **Track Order Status** to view the progress stepper timeline.
   - Click the **Cancel Order** button (available while status is `PENDING`). Verify that the status turns to `CANCELLED`, order timeline reflects the cancellation, and item stock levels are restored in the database.
