/**
 * Antigravity E-Commerce Global JavaScript File (main.js)
 */
document.addEventListener('DOMContentLoaded', () => {
    initScrollShadow();
    initMobileMenu();
    initGlobalWishlist();
    initMessagesToasts();
});

/**
 * 1. NAVBAR SCROLL SHADOW TRIGGER (using IntersectionObserver)
 */
function initScrollShadow() {
    const header = document.querySelector('.header-wrapper');
    if (!header) return;

    // Create a sentinel element at the absolute top of the body
    const sentinel = document.createElement('div');
    sentinel.id = 'scroll-sentinel';
    sentinel.style.position = 'absolute';
    sentinel.style.top = '0';
    sentinel.style.left = '0';
    sentinel.style.height = '1px';
    sentinel.style.width = '1px';
    sentinel.style.pointerEvents = 'none';
    document.body.prepend(sentinel);

    const observer = new IntersectionObserver((entries) => {
        entries.forEach(entry => {
            if (!entry.isIntersecting) {
                header.classList.add('header-scrolled');
            } else {
                header.classList.remove('header-scrolled');
            }
        });
    }, {
        root: null, // viewport
        threshold: 0
    });

    observer.observe(sentinel);
}

/**
 * 2. MOBILE MENU HAMBURGER DRAWER TOGGLES
 */
function initMobileMenu() {
    const hamburger = document.querySelector('.hamburger');
    const mobilePanel = document.querySelector('.mobile-nav-panel');

    if (hamburger && mobilePanel) {
        hamburger.addEventListener('click', () => {
            hamburger.classList.toggle('open');
            mobilePanel.classList.toggle('active');
            
            // Prevent body scroll when panel is active
            if (mobilePanel.classList.contains('active')) {
                document.body.style.overflow = 'hidden';
            } else {
                document.body.style.overflow = '';
            }
        });
    }
}

/**
 * 3. COOKIE PARSER FOR CSRF TOKEN RETRIEVAL
 */
function getCsrfToken() {
    let cookieValue = null;
    if (document.cookie && document.cookie !== '') {
        const cookies = document.cookie.split(';');
        for (let i = 0; i < cookies.length; i++) {
            const cookie = cookies[i].trim();
            if (cookie.substring(0, 10) === 'csrftoken=') {
                cookieValue = decodeURIComponent(cookie.substring(10));
                break;
            }
        }
    }
    return cookieValue;
}

/**
 * 4. AJAX DYNAMIC TOAST NOTIFICATION SYSTEM
 */
function showToast(message, type = 'success') {
    // Check if container exists, otherwise create it
    let toastContainer = document.querySelector('.toast-container');
    if (!toastContainer) {
        toastContainer = document.createElement('div');
        toastContainer.className = 'toast-container';
        document.body.appendChild(toastContainer);
    }

    // Create Toast Div
    const toast = document.createElement('div');
    toast.className = `toast toast-${type}`;
    
    // HTML Inner Content
    toast.innerHTML = `
        <div class="toast-content">${message}</div>
        <button type="button" class="toast-close" aria-label="Close message">&times;</button>
    `;

    toastContainer.appendChild(toast);

    // Auto Dismiss after 3 seconds
    const dismissTimeout = setTimeout(() => {
        dismissToast(toast);
    }, 3000);

    // Close button listener
    toast.querySelector('.toast-close').addEventListener('click', () => {
        clearTimeout(dismissTimeout);
        dismissToast(toast);
    });
}

function dismissToast(toast) {
    toast.classList.add('toast-dismiss');
    toast.addEventListener('animationend', () => {
        toast.remove();
        // Remove container if empty
        const container = document.querySelector('.toast-container');
        if (container && container.children.length === 0) {
            container.remove();
        }
    });
}

/**
 * 5. GLOBAL WISHLIST SYSTEM (using localStorage)
 */
function initGlobalWishlist() {
    const wishlistKey = 'ecommerce_wishlist';
    
    // Retrieve wishlist from localStorage
    let wishlist = JSON.parse(localStorage.getItem(wishlistKey)) || [];

    // Sync button statuses on page load
    const syncWishlistUI = () => {
        document.querySelectorAll('.wishlist-toggle-btn').forEach(btn => {
            const pId = btn.dataset.productId;
            if (wishlist.includes(pId)) {
                btn.classList.add('wished');
            } else {
                btn.classList.remove('wished');
            }
        });
    };

    syncWishlistUI();

    // Delegate heart click event
    document.addEventListener('click', (e) => {
        const btn = e.target.closest('.wishlist-toggle-btn');
        if (!btn) return;

        e.preventDefault();
        const pId = btn.dataset.productId;
        
        if (wishlist.includes(pId)) {
            // Remove from wishlist
            wishlist = wishlist.filter(id => id !== pId);
            btn.classList.remove('wished');
            showToast('Item removed from your wishlist.', 'info');
        } else {
            // Add to wishlist
            wishlist.push(pId);
            btn.classList.add('wished');
            showToast('Item added to your wishlist.', 'success');
        }

        localStorage.setItem(wishlistKey, JSON.stringify(wishlist));
    });
}

/**
 * 6. INITIALIZE BACKEND DJANGO MESSAGES TOASTS ON LOAD
 */
function initMessagesToasts() {
    // If backend messages are rendered, show them as toasts
    const backendMessages = document.querySelectorAll('.backend-msg-item');
    backendMessages.forEach(msg => {
        const text = msg.dataset.message;
        const type = msg.dataset.tags || 'info'; // e.g. success, danger, warning
        showToast(text, type);
    });
}
