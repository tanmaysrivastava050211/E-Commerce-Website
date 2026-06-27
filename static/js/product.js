/**
 * Antigravity E-Commerce Products App Scripts (product.js)
 */
document.addEventListener('DOMContentLoaded', () => {
    initCatalogSliders();
    initDetailGallery();
    initDetailStepper();
    initMobileStickyCart();
});

/**
 * 1. SYNC PRICE SLIDERS WITH TEXT LABELS
 */
function initCatalogSliders() {
    const minSlider = document.getElementById('price-min-slider');
    const maxSlider = document.getElementById('price-max-slider');
    const minValText = document.getElementById('price-min-val');
    const maxValText = document.getElementById('price-max-val');

    if (minSlider && maxSlider) {
        minSlider.addEventListener('input', function() {
            // Prevent min slider from exceeding max slider
            if (parseFloat(this.value) > parseFloat(maxSlider.value)) {
                this.value = maxSlider.value;
            }
            if (minValText) minValText.textContent = this.value;
        });

        maxSlider.addEventListener('input', function() {
            // Prevent max slider from falling below min slider
            if (parseFloat(this.value) < parseFloat(minSlider.value)) {
                this.value = minSlider.value;
            }
            if (maxValText) maxValText.textContent = this.value;
        });
    }
}

/**
 * 2. PRODUCT GALLERY IMAGE SWITCHER
 */
function initDetailGallery() {
    const thumbnails = document.querySelectorAll('.thumbnail-btn');
    const mainImg = document.getElementById('main-product-image');

    if (thumbnails.length > 0 && mainImg) {
        thumbnails.forEach(btn => {
            btn.addEventListener('click', function(e) {
                e.preventDefault();
                
                // Swap main image src
                const targetUrl = this.dataset.imageUrl;
                mainImg.src = targetUrl;

                // Sync active class
                thumbnails.forEach(t => t.classList.remove('active'));
                this.classList.add('active');
            });
        });
    }
}

/**
 * 3. QUANTITY STEPPER ON DETAIL PAGE
 */
function initDetailStepper() {
    const originalControls = document.getElementById('original-purchase-controls');
    if (!originalControls) return;

    const btnMinus = originalControls.querySelector('.btn-minus');
    const btnPlus = originalControls.querySelector('.btn-plus');
    const qtyInput = originalControls.querySelector('#detail-qty-input');

    if (btnMinus && btnPlus && qtyInput) {
        const minVal = parseInt(qtyInput.min) || 1;
        const maxVal = parseInt(qtyInput.max) || 999;

        btnPlus.addEventListener('click', () => {
            let val = parseInt(qtyInput.value);
            if (val < maxVal) {
                val++;
                qtyInput.value = val;
            } else {
                showToast(`Only ${maxVal} units available in stock.`, 'warning');
            }
        });

        btnMinus.addEventListener('click', () => {
            let val = parseInt(qtyInput.value);
            if (val > minVal) {
                val--;
                qtyInput.value = val;
            }
        });
    }
}

/**
 * 4. MOBILE STICKY ADD-TO-CART BAR (Visibility via IntersectionObserver)
 */
function initMobileStickyCart() {
    const originalBtn = document.getElementById('btn-add-to-cart-detail');
    const stickyBar = document.getElementById('mobile-sticky-cart-bar');

    if (!originalBtn || !stickyBar) return;

    const observerOptions = {
        root: null, // Viewport
        threshold: 0 // Trigger when button is 100% out of view
    };

    const observer = new IntersectionObserver((entries) => {
        entries.forEach(entry => {
            // If the original button is not intersecting (scrolled out of view), show sticky bar
            if (!entry.isIntersecting) {
                stickyBar.classList.remove('hidden-sticky');
                stickyBar.style.display = 'flex';
            } else {
                stickyBar.classList.add('hidden-sticky');
                // Hide display after transition completes
                setTimeout(() => {
                    if (entry.isIntersecting) {
                        stickyBar.style.display = 'none';
                    }
                }, 200);
            }
        });
    }, observerOptions);

    observer.observe(originalBtn);
}
