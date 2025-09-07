from flask import Flask, render_template, request, jsonify, flash, redirect, url_for
from models import db, Order
from config import Config
from email_utils import send_warehouse_email
import uuid
from datetime import datetime

app = Flask(__name__)
app.config.from_object(Config)


db.init_app(app)

# product dropdown
PRODUCTS = [
    'Wireless Headphones',
    'Bluetooth Speaker',
    'Smart Watch',
    'Phone Case',
    'Laptop Stand',
    'USB Cable'
]

@app.route('/')
def index():
    return render_template('index.html', products=PRODUCTS)

@app.route('/submit-order', methods=['POST'])
def submit_order():
    try:
       
        customer_name = request.form['customer_name']
        customer_id = request.form['customer_id']
        quantity = int(request.form['quantity'])
        product = request.form['product']
        product_cost = float(request.form['product_cost'])
        user_email = request.form['user_email']
        
        # generate unique order_id
        order_id = f"ORD-{datetime.now().strftime('%Y%m%d')}-{str(uuid.uuid4())[:8].upper()}"
        
        # create order in database
        new_order = Order(
            order_id=order_id,
            customer_name=customer_name,
            customer_id=customer_id,
            quantity=quantity,
            product=product,
            product_cost=product_cost,
            user_email=user_email
        )
        
        db.session.add(new_order)
        db.session.commit()
        
        # send email to warehouse email
        send_warehouse_email(new_order.to_dict())
        
        flash(f'Order {order_id} submitted successfully', 'success')
        return redirect(url_for('index'))
        
    except Exception as e:
        flash(f'Error submitting order: {str(e)}', 'error')
        return redirect(url_for('index'))

@app.route('/orders')
def view_orders():
    orders = Order.query.order_by(Order.created_at.desc()).all()
    return render_template('orders.html', orders=orders)

@app.route('/confirm-order/<order_id>')
def confirm_order_webhook(order_id):
    """Webhook endpoint for warehouse confirmation button"""
    try:
        order = Order.query.filter_by(order_id=order_id).first()
        if order:
            order.status = 'Confirmed'
            order.updated_at = datetime.utcnow()
            db.session.commit()
            return f"Order {order_id} confirmed successfully"
        else:
            return f"Order {order_id} not found", 404
    except Exception as e:
        return f"Error confirming order: {str(e)}", 500

if __name__ == '__main__':
    with app.app_context():
        db.create_all()  
    app.run(debug=True)