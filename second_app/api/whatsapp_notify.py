from twilio.rest import Client

def send_whatsapp():

    account_sid = ""
    auth_token = ""

    client = Client(account_sid, auth_token)

    message = client.messages.create(
        body="Hello from Frappe ERP!",
        from_="whatsapp:+917395829944",  # Twilio sandbox number
        to="whatsapp:+919790165058"
    )

    print(message.sid)


from twilio.rest import Client
import frappe

def sales_order_whatsapp(doc, method=None):
    account_sid = ""
    auth_token = ""

    client = Client(account_sid, auth_token)

    customer_name = doc.customer
    sales_order_no = doc.name

    message_body = f"""
Sales Order Created

Order No: {sales_order_no}
Customer: {customer_name}
"""

    message = client.messages.create(
        body=message_body,
        from_="whatsapp:+14155238886",
        to="whatsapp:+917395829944" 
    )

    frappe.logger().info(
        f"WhatsApp sent for Sales Order {sales_order_no}: {message.sid}"
    )