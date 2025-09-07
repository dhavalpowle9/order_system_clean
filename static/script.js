document.addEventListener('DOMContentLoaded', function() {
    const form = document.querySelector('.order-form');
    const productSelect = document.getElementById('product');
    const costInput = document.getElementById('product_cost');
    
    
    const productCosts = {
        'Wireless Headphones': 250.00,
        'Bluetooth Speaker': 2000.00,
        'Smart Watch': 10000.00,
        'Phone Case': 400.00,
        'Laptop Stand': 900.00,
        'USB Cable': 300.00
    };
    
    // Auto-fill of cost when product is selected
    productSelect.addEventListener('change', function() {
        const selectedProduct = this.value;
        if (selectedProduct && productCosts[selectedProduct]) {
            costInput.value = productCosts[selectedProduct];
        }
    });
    
    // Validation of Form
    form.addEventListener('submit', function(e) {
        const quantity = document.getElementById('quantity').value;
        const cost = document.getElementById('product_cost').value;
        
        if (quantity <= 0) {
            alert('Quantity should be greater than 0');
            e.preventDefault();
            return;
        }
        
        if (cost <= 0) {
            alert('Product cost should be greater than 0');
            e.preventDefault();
            return;
        }
    });
});