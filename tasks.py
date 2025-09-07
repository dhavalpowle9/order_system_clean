from celery_app import celery_app
from app import app
from models import db, Order
from email_utils import fetch_warehouse_emails, analyze_email_with_llm
from datetime import datetime

@celery_app.task(name="tasks.check_warehouse_emails")
def check_warehouse_emails():
    """background task to check warehouse confirmation emails"""
    with app.app_context():
        try:
            emails = fetch_warehouse_emails()
            print(f"Found {len(emails)} new emails from warehouse")

            for email_data in emails:
                analysis = analyze_email_with_llm(email_data['content'])
                if analysis['is_confirmation'] and analysis['confidence'] > 0.7:
                    order_id = analysis['order_id']
                    if order_id:
                        order = Order.query.filter_by(order_id=order_id).first()
                        if order:
                            order.status = 'Confirmed'
                            order.updated_at = datetime.utcnow()
                            db.session.commit()
                            print(f"Order {order_id} status updated to Confirmed")
                        else:
                            print(f"Order {order_id} not found")
        except Exception as e:
            print(f"Error in check_warehouse_emails task: {e}")
