import smtplib
import imaplib
import email
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from config import Config
import openai


openai.api_key = Config.OPENAI_API_KEY

def send_warehouse_email(order_data):
    
    try:
        # message
        msg = MIMEMultipart('alternative')
        msg['Subject'] = f"New Order - {order_data['order_id']}"
        msg['From'] = Config.EMAIL_USER
        msg['To'] = Config.WAREHOUSE_EMAIL
        
        # mail content
        html_content = f"""
        <html>
            <body>
                <h2>New Order Received</h2>
                <p><strong>Order ID:</strong> {order_data['order_id']}</p>
                <p><strong>Customer:</strong> {order_data['customer_name']} ({order_data['customer_id']})</p>
                <p><strong>Product:</strong> {order_data['product']}</p>
                <p><strong>Quantity:</strong> {order_data['quantity']}</p>
                <p><strong>Cost:</strong> ₹{order_data['product_cost']}</p>
                <p><strong>Customer Email:</strong> {order_data['user_email']}</p>
                
                <div style="margin: 20px 0;">
                    <a href="http://localhost:5000/confirm-order/{order_data['order_id']}" 
                       style="background-color: #4CAF50; color: white; padding: 10px 20px; 
                              text-decoration: none; border-radius: 5px; display: inline-block;">
                        CONFIRM ORDER
                    </a>
                </div>
                
                <p>Please confirm this order when items are ready for dispatch.</p>
            </body>
        </html>
        """
        
       
        html_part = MIMEText(html_content, 'html')
        msg.attach(html_part)
        
        #send email
        with smtplib.SMTP(Config.EMAIL_HOST, Config.EMAIL_PORT) as server:
            server.starttls()
            server.login(Config.EMAIL_USER, Config.EMAIL_PASSWORD)
            server.send_message(msg)
            
        print(f"Warehouse email sent for order {order_data['order_id']}")
        
    except Exception as e:
        print(f"Error sending email: {str(e)}")

def fetch_warehouse_emails():
    """Fetch unread emails from warehouse"""
    try:
        mail = imaplib.IMAP4_SSL(Config.IMAP_HOST, Config.IMAP_PORT)
        mail.login(Config.EMAIL_USER, Config.EMAIL_PASSWORD)
        mail.select('inbox')
        
        # search for unread emails from warehouse email
        status, messages = mail.search(None, f'UNSEEN FROM "{Config.WAREHOUSE_EMAIL}"')
        
        emails = []
        for msg_id in messages[0].split():
            status, msg_data = mail.fetch(msg_id, '(RFC822)')
            email_message = email.message_from_bytes(msg_data[0][1])
            
            #get email content
            content = ""
            if email_message.is_multipart():
                for part in email_message.walk():
                    if part.get_content_type() == "text/plain":
                        content = part.get_payload(decode=True).decode()
                        break
            else:
                content = email_message.get_payload(decode=True).decode()
            
            emails.append({
                'subject': email_message['Subject'],
                'content': content,
                'message_id': msg_id
            })
            
            #mark as read
            mail.store(msg_id, '+FLAGS', '\\Seen')
        
        mail.close()
        mail.logout()
        return emails
        
    except Exception as e:
        print(f"Error fetching emails: {str(e)}")
        return []

def analyze_email_with_llm(email_content):
    """Use LLM to analyze warehouse confirmation emails"""
    try:
        prompt = f"""
        Analyze this email and determine if it's a warehouse order confirmation.
        Extract the order ID if present.
        
        Email content: {email_content}
        
        Return your response in this exact JSON format:
        {{
            "is_confirmation": true/false,
            "order_id": "order_id_if_found_or_null",
            "confidence": 0.0-1.0
        }}
        """
        
        response = openai.chat.completions.create(
            model="gpt-3.5-turbo",
            messages=[{"role": "user", "content": prompt}],
            temperature=0.1
        )
        
        
        import json
        result = json.loads(response.choices[0].message.content)
        return result
        
    except Exception as e:
        print(f"Error analyzing email with LLM: {str(e)}")
        return {"is_confirmation": False, "order_id": None, "confidence": 0.0}