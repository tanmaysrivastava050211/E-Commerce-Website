/**
 * Antigravity E-Commerce Accounts Authentication Script (auth.js)
 */
document.addEventListener('DOMContentLoaded', () => {
    initPasswordVisibilityToggle();
    initPasswordStrengthIndicator();
    initRegistrationValidation();
});

/**
 * 1. PASSWORD SHOW/HIDE TOGGLERS
 */
function initPasswordVisibilityToggle() {
    const toggleButtons = document.querySelectorAll('.password-toggle-btn');
    
    toggleButtons.forEach(btn => {
        btn.addEventListener('click', function(e) {
            e.preventDefault();
            const wrapper = this.closest('.input-wrapper');
            const input = wrapper.querySelector('input');
            const eyeIcon = this.querySelector('.eye-icon');

            if (input.type === 'password') {
                input.type = 'text';
                eyeIcon.classList.remove('eye-closed');
                eyeIcon.classList.add('eye-open');
                // Change visually
                eyeIcon.style.opacity = '1';
            } else {
                input.type = 'password';
                eyeIcon.classList.remove('eye-open');
                eyeIcon.classList.add('eye-closed');
                eyeIcon.style.opacity = '0.6';
            }
        });
    });
}

/**
 * 2. LIVE PASSWORD STRENGTH RATING
 */
function initPasswordStrengthIndicator() {
    const pwdInput = document.getElementById('id_password1');
    const strengthBar = document.querySelector('.password-strength-bar');
    const strengthText = document.querySelector('.password-strength-text');

    if (!pwdInput || !strengthBar || !strengthText) return;

    pwdInput.addEventListener('input', function() {
        const val = this.value;
        let score = 0;

        if (val.length === 0) {
            strengthBar.className = 'password-strength-bar';
            strengthText.textContent = 'Password Strength';
            return;
        }

        // Length checks
        if (val.length >= 6) score++;
        if (val.length >= 10) score++;
        
        // Character variety checks
        if (/[A-Z]/.test(val)) score++;
        if (/[0-9]/.test(val)) score++;
        if (/[^A-Za-z0-9]/.test(val)) score++;

        // Apply classification
        if (val.length < 6) {
            strengthBar.className = 'password-strength-bar strength-weak';
            strengthText.textContent = 'Strength: Weak (Too short)';
        } else if (score <= 2) {
            strengthBar.className = 'password-strength-bar strength-weak';
            strengthText.textContent = 'Strength: Weak';
        } else if (score <= 4) {
            strengthBar.className = 'password-strength-bar strength-medium';
            strengthText.textContent = 'Strength: Medium';
        } else {
            strengthBar.className = 'password-strength-bar strength-strong';
            strengthText.textContent = 'Strength: Strong! ✓';
        }
    });
}

/**
 * 3. CLIENT FORM REGISTRATION VALIDATIONS
 */
function initRegistrationValidation() {
    const registerForm = document.getElementById('register-form');
    if (!registerForm) return;

    registerForm.addEventListener('submit', function(e) {
        let hasErrors = false;
        
        const pwd1 = document.getElementById('id_password1');
        const pwd2 = document.getElementById('id_password2');

        // Reset previous errors
        document.querySelectorAll('.field-errors').forEach(el => el.remove());
        document.querySelectorAll('.form-input, input').forEach(el => el.classList.remove('input-error'));

        // Check required inputs
        const requiredInputs = registerForm.querySelectorAll('input[required]');
        requiredInputs.forEach(input => {
            if (!input.value.trim()) {
                hasErrors = true;
                showFieldError(input, 'This field is required.');
            }
        });

        // Match passwords check
        if (pwd1 && pwd2 && pwd1.value !== pwd2.value) {
            hasErrors = true;
            showFieldError(pwd2, 'Passwords do not match.');
        }

        // Validate password length
        if (pwd1 && pwd1.value.length > 0 && pwd1.value.length < 6) {
            hasErrors = true;
            showFieldError(pwd1, 'Password must be at least 6 characters.');
        }

        if (hasErrors) {
            e.preventDefault();
            showToast('Please correct form errors before registering.', 'danger');
        }
    });
}

function showFieldError(inputEl, errorMessage) {
    inputEl.classList.add('input-error');
    const group = inputEl.closest('.form-group');
    group.classList.add('has-error');

    const errDiv = document.createElement('div');
    errDiv.className = 'field-errors';
    errDiv.innerHTML = `<span class="error-text">${errorMessage}</span>`;
    
    group.appendChild(errDiv);
}
