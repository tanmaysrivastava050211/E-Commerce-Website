/**
 * Antigravity E-Commerce Shopping Cart Controller (cart.js)
 */
document.addEventListener('DOMContentLoaded', () => {
    initCartInteractivity();
});

/**
 * 1. INITIALIZE CART HOOKS AND EVENT DELEGATION
 */
function initCartInteractivity() {
    // Intercept "Add to Cart" globally
    document.addEventListener('click', (e) => {
        const btn = e.target.closest('.btn-add-to-cart');
        if (!btn) return;

        e.preventDefault();
        const pId = btn.dataset.productId;
        
        // Check if there is a quantity input on the product detail page, otherwise default to 1
        const detailQtyInput = document.getElementById('detail-qty-input');
        const quantity = detailQtyInput ? parseInt(detailQtyInput.value) : 1;

        addToCart(pId, quantity, btn);
    });

    // Intercept quantity changes inside Cart page steppers
    const cartItemsWrapper = document.getElementById('cart-content-wrapper');
    if (cartItemsWrapper) {
        cartItemsWrapper.addEventListener('click', (e) => {
            const btn = e.target.closest('.stepper-btn');
            if (!btn) return;

            const stepper = btn.closest('.quantity-stepper');
            const itemId = stepper.dataset.itemId;
            const input = stepper.querySelector('.qty-input');
            const isPlus = btn.classList.contains('btn-cart-plus');
            
            let currentVal = parseInt(input.value);
            const minVal = parseInt(input.min) || 1;
            const maxVal = parseInt(input.max) || 999;

            if (isPlus) {
                if (currentVal < maxVal) {
                    currentVal++;
                    input.value = currentVal;
                    debouncedUpdateCartItem(itemId, currentVal, input);
                } else {
                    showToast(`Cannot exceed maximum available stock of ${maxVal} units.`, 'warning');
                }
            } else {
                if (currentVal > minVal) {
                    currentVal--;
                    input.value = currentVal;
                    debouncedUpdateCartItem(itemId, currentVal, input);
                }
            }
        });

        // Intercept remove button clicks inside Cart page
        cartItemsWrapper.addEventListener('click', (e) => {
            const btn = e.target.closest('.btn-remove-item');
            if (!btn) return;

            const itemId = btn.dataset.itemId;
            removeCartItem(itemId, btn);
        });
    }
}

/**
 * 2. ADD TO CART AJAX FLOW
 */
function addToCart(productId, quantity, buttonEl = null) {
    if (buttonEl) {
        buttonEl.disabled = true;
        buttonEl.innerHTML = '<span class="spinner"></span>';
    }

    const csrfToken = getCsrfToken();

    fetch('/cart/add/', {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json',
            'X-CSRFToken': csrfToken
        },
        body: JSON.stringify({
            product_id: productId,
            quantity: quantity
        })
    })
    .then(response => {
        if (!response.ok) {
            return response.json().then(err => { throw new Error(err.message || 'Server error occurred.') });
        }
        return response.json();
    })
    .then(data => {
        if (data.success) {
            // Update navbar count badge
            updateCartBadge(data.cart_count);
            showToast(data.message, 'success');
            
            // Trigger temporary success button style if exists
            if (buttonEl) {
                buttonEl.classList.add('btn-success');
                buttonEl.textContent = 'Added! ✓';
                setTimeout(() => {
                    buttonEl.classList.remove('btn-success');
                    buttonEl.disabled = false;
                    buttonEl.textContent = 'Add to Cart';
                }, 1500);
            }
        }
    })
    .catch(error => {
        showToast(error.message || 'Could not add product to cart.', 'danger');
        if (buttonEl) {
            buttonEl.disabled = false;
            buttonEl.textContent = 'Add to Cart';
        }
    });
}

/**
 * 3. UPDATE QUANTITY AJAX DEBOUNCED FLOW
 */
let updateDebounceTimeout = null;

function debouncedUpdateCartItem(itemId, quantity, inputEl) {
    clearTimeout(updateDebounceTimeout);
    
    // Set loading spinner state on cell if possible
    const row = inputEl.closest('.cart-item-row') || inputEl.closest('.cart-mobile-card');
    const totalCell = row.querySelector('.line-total-display');
    if (totalCell) {
        totalCell.innerHTML = '<span class="spinner" style="width:16px; height:16px; border-width:2px;"></span>';
    }

    updateDebounceTimeout = setTimeout(() => {
        updateCartItem(itemId, quantity, inputEl);
    }, 500);
}

function updateCartItem(itemId, quantity, inputEl) {
    const csrfToken = getCsrfToken();
    const row = inputEl.closest('.cart-item-row') || inputEl.closest('.cart-mobile-card');
    const totalCell = row.querySelector('.line-total-display');

    fetch('/cart/update/', {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json',
            'X-CSRFToken': csrfToken
        },
        body: JSON.stringify({
            item_id: itemId,
            quantity: quantity
        })
    })
    .then(response => {
        if (!response.ok) {
            return response.json().then(err => { throw new Error(err.message || 'Server error occurred.') });
        }
        return response.json();
    })
    .then(data => {
        if (data.success) {
            if (data.deleted) {
                // Fade out row and remove from DOM
                row.style.transition = 'opacity 0.25s ease';
                row.style.opacity = '0';
                setTimeout(() => {
                    row.remove();
                    checkEmptyCartState(data.cart_count);
                }, 250);
            } else {
                // Update line total text
                if (totalCell) totalCell.textContent = data.item_total;
            }
            
            // Update Summary Card Values
            updateSummaryDetails(data);
            updateCartBadge(data.cart_count);
            showToast('Cart quantities synchronized.', 'success');
        }
    })
    .catch(error => {
        showToast(error.message || 'Could not synchronize cart quantity.', 'danger');
        // Reset input to original if error occurs (we reload cart detail page to recover cleanly)
        setTimeout(() => {
            window.location.reload();
        }, 1000);
    });
}

/**
 * 4. REMOVE ITEM AJAX FLOW
 */
function removeCartItem(itemId, buttonEl) {
    const row = buttonEl.closest('.cart-item-row') || buttonEl.closest('.cart-mobile-card');
    row.style.opacity = '0.5';

    const csrfToken = getCsrfToken();

    fetch('/cart/remove/', {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json',
            'X-CSRFToken': csrfToken
        },
        body: JSON.stringify({
            item_id: itemId
        })
    })
    .then(response => {
        if (!response.ok) {
            throw new Error('Server error occurred during item removal.');
        }
        return response.json();
    })
    .then(data => {
        if (data.success) {
            // Remove row from DOM
            row.style.transition = 'opacity 0.25s ease';
            row.style.opacity = '0';
            setTimeout(() => {
                row.remove();
                checkEmptyCartState(data.cart_count);
            }, 250);

            // Update details
            updateSummaryDetails(data);
            updateCartBadge(data.cart_count);
            showToast('Product removed from shopping cart.', 'info');
        }
    })
    .catch(error => {
        showToast('Failed to remove item. Please try again.', 'danger');
        row.style.opacity = '1';
    });
}

/**
 * 5. HELPER: UPDATE NAVBAR BADGE BUBBLE
 */
function updateCartBadge(count) {
    const badges = document.querySelectorAll('.badge-count');
    badges.forEach(badge => {
        if (count > 0) {
            badge.textContent = count;
            badge.classList.remove('hidden-element');
        } else {
            badge.classList.add('hidden-element');
            badge.textContent = '0';
        }
    });
}

/**
 * 6. HELPER: DYNAMIC UPDATE OF ORDER TOTALS
 */
function updateSummaryDetails(data) {
    const subtotalText = document.getElementById('summary-subtotal');
    const shippingText = document.getElementById('summary-shipping');
    const taxText = document.getElementById('summary-tax');
    const totalText = document.getElementById('summary-total');
    const freeShippingIndicator = document.getElementById('free-shipping-indicator');

    if (subtotalText) subtotalText.textContent = data.cart_total;
    if (shippingText) shippingText.textContent = data.shipping;
    if (taxText) taxText.textContent = data.tax;
    if (totalText) totalText.textContent = data.total;

    // Dynamically adjust the free shipping shortage warning banner
    if (freeShippingIndicator && data.cart_total) {
        const subtotalVal = parseFloat(data.cart_total.replace('₹', ''));
        if (subtotalVal < 999 && subtotalVal > 0) {
            const shortage = 999 - subtotalVal;
            const progress = Math.min((subtotalVal / 999) * 100, 100);
            
            freeShippingIndicator.innerHTML = `
                <p class="free-shipping-text" id="free-shipping-text">Add <strong>₹<span id="shipping-shortage">${shortage.toFixed(2)}</span></strong> more for Free Shipping!</p>
                <div class="progress-bar-bg">
                    <div class="progress-bar-fill" id="shipping-progress-bar" style="width: ${progress}%"></div>
                </div>
            `;
        } else if (subtotalVal >= 999) {
            freeShippingIndicator.innerHTML = `
                <p class="free-shipping-success" id="free-shipping-text">🎉 Your order qualifies for Free Shipping!</p>
                <div class="progress-bar-bg">
                    <div class="progress-bar-fill" id="shipping-progress-bar" style="width: 100%"></div>
                </div>
            `;
        }
    }
}

/**
 * 7. HELPER: TRIGGER EMPTY CART INTERFACE IF ITEMS ARE ZERO
 */
function checkEmptyCartState(cartCount) {
    if (cartCount === 0) {
        const cartContent = document.getElementById('cart-content-wrapper');
        const emptyState = document.getElementById('empty-cart-state');
        if (cartContent) cartContent.remove();
        if (emptyState) emptyState.classList.remove('hidden-element');
    }
}
