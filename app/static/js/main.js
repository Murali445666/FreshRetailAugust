// Common JavaScript functionality

// Auto-submit form when sort option changes
document.addEventListener('DOMContentLoaded', function() {
    const sortSelect = document.getElementById('sort-select');
    if (sortSelect) {
        sortSelect.addEventListener('change', function() {
            this.form.submit();
        });
    }

    // Add to cart functionality
    const addToCartButtons = document.querySelectorAll('.add-to-cart');
    addToCartButtons.forEach(button => {
        button.addEventListener('click', function(e) {
            e.preventDefault();
            const productId = this.dataset.productId;
            // TODO: Implement add to cart functionality
            alert('Product added to cart!');
        });
    });

    // Update quantity functionality
    const quantityInputs = document.querySelectorAll('.quantity-input');
    quantityInputs.forEach(input => {
        input.addEventListener('change', function() {
            const productId = this.dataset.productId;
            const newQuantity = this.value;
            // TODO: Implement quantity update functionality
            alert('Quantity updated!');
        });
    });

    // Remove item functionality
    const removeButtons = document.querySelectorAll('.remove-item');
    removeButtons.forEach(button => {
        button.addEventListener('click', function(e) {
            e.preventDefault();
            const productId = this.dataset.productId;
            // TODO: Implement remove item functionality
            alert('Item removed from cart!');
        });
    });

    // Checkout step navigation
    const nextButtons = document.querySelectorAll('.next-step');
    const prevButtons = document.querySelectorAll('.prev-step');
    
    nextButtons.forEach(button => {
        button.addEventListener('click', function(e) {
            e.preventDefault();
            const currentStep = this.closest('.checkout-step');
            const nextStep = currentStep.nextElementSibling;
            if (nextStep && nextStep.classList.contains('checkout-step')) {
                currentStep.classList.remove('active');
                nextStep.classList.add('active');
            }
        });
    });

    prevButtons.forEach(button => {
        button.addEventListener('click', function(e) {
            e.preventDefault();
            const currentStep = this.closest('.checkout-step');
            const prevStep = currentStep.previousElementSibling;
            if (prevStep && prevStep.classList.contains('checkout-step')) {
                currentStep.classList.remove('active');
                prevStep.classList.add('active');
            }
        });
    });
}); 