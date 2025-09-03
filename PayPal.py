# templates/paypal.py
import random
import smtplib
import time
from datetime import datetime
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText

def generate_email(receiver_email, smtp_details):
    """Generate PayPal email HTML content"""
    try:
        return create_email_body(receiver_email, smtp_details)
    except Exception as e:
        raise Exception(f"Failed to generate email: {str(e)}")

def send_email(recipients, senders, passwords, smtp_server, smtp_port, log):
    """
    Send bulk emails using PayPal template
    Args:
        recipients: List of recipient emails
        senders: List of sender emails
        passwords: List of sender passwords
        smtp_server: SMTP server address
        smtp_port: SMTP port number
        log: Callback function for logging
    Returns:
        bool: True if all emails sent successfully, False otherwise
    """
    # Validate inputs
    if not all([recipients, senders, passwords]):
        log("❌ Missing required parameters (recipients/senders/passwords)", error=True)
        return False

    if not smtp_server or not smtp_port:
        log("❌ SMTP server/port not configured", error=True)
        return False

    total_sent = 0
    try:
        log(f"📤 Starting to send {len(recipients)} emails using {len(senders)} sender accounts")

        for sender, password in zip(senders, passwords):
            try:
                # Establish SMTP connection
                log(f"🔗 Connecting to {smtp_server}:{smtp_port} as {sender}")
                with smtplib.SMTP(smtp_server, smtp_port) as server:
                    server.starttls()
                    server.login(sender, password)
                    log(f"✅ Logged in successfully as {sender}")

                    for i, receiver in enumerate(recipients, 1):
                        try:
                            # Create message container
                            msg = MIMEMultipart('mixed')
                            msg['From'] = sender
                            msg['To'] = receiver
                            msg['Subject'] = f"Your Transaction Summary - {datetime.now().strftime('%m/%d/%Y')}"

                            # Generate email body
                            email_html = generate_email(receiver, {
                                'server': smtp_server,
                                'port': smtp_port,
                                'sender': sender,
                                'password': password,
                                'tfn': "1 (800) 000-0000"
                            })

                            # Convert HTML to PDF and attach as PDF
                            try:
                                import tempfile
                                import xhtml2pdf.pisa as pisa
                                from io import BytesIO
                                from email.mime.application import MIMEApplication
                                
                                # Create temporary PDF file
                                tmp_pdf_path = tempfile.mktemp(suffix='.pdf')
                                
                                # Prepare complete HTML with styling
                                complete_html = f"""
                                <!DOCTYPE html>
                                <html>
                                <head>
                                    <meta charset="UTF-8">
                                    <title>Email Content</title>
                                    <style>
                                        body {{
                                            font-family: Arial, sans-serif;
                                            margin: 0;
                                            padding: 20px;
                                            line-height: 1.6;
                                        }}
                                    </style>
                                </head>
                                <body>
                                    {email_html}
                                </body>
                                </html>
                                """
                                
                                # Convert HTML to PDF
                                result_buffer = BytesIO()
                                pisa_status = pisa.CreatePDF(
                                    src=complete_html,
                                    dest=result_buffer,
                                    encoding='UTF-8'
                                )
                                
                                if not pisa_status.err:
                                    # Write PDF to file
                                    with open(tmp_pdf_path, "wb") as pdf_file:
                                        pdf_file.write(result_buffer.getvalue())
                                    
                                    # Attach PDF to email
                                    with open(tmp_pdf_path, 'rb') as pdf_file:
                                        pdf_content = pdf_file.read()
                                        pdf_attachment = MIMEApplication(pdf_content, _subtype="pdf")
                                        pdf_attachment.add_header('Content-Disposition', 'attachment; filename="email.pdf"')
                                        pdf_attachment.add_header('Content-Type', 'application/pdf')
                                        msg.attach(pdf_attachment)
                                        log(f"✅ PDF successfully attached to email")
                                    
                                    # Clean up
                                    import os
                                    os.unlink(tmp_pdf_path)
                                else:
                                    # Fallback to HTML as attachment if PDF conversion fails
                                    log(f"⚠️ PDF conversion failed, falling back to HTML as attachment")
                                    html_attachment = MIMEApplication(email_html.encode('utf-8'), _subtype='html')
                                    html_attachment.add_header('Content-Disposition', 'attachment; filename="email.html"')
                                    msg.attach(html_attachment)
                            except Exception as e:
                                # Fallback to HTML as attachment if PDF conversion fails
                                log(f"⚠️ PDF conversion error: {str(e)}, falling back to HTML as attachment")
                                html_attachment = MIMEApplication(email_html.encode('utf-8'), _subtype='html')
                                html_attachment.add_header('Content-Disposition', 'attachment; filename="email.html"')
                                msg.attach(html_attachment)

                            # Send email
                            server.sendmail(sender, receiver, msg.as_string())
                            total_sent += 1
                            log(f"✅ [{i}/{len(recipients)}] Sent to {receiver}")

                            # Add delay between emails (1-3 seconds)
                            delay = random.uniform(1, 3)
                            if i < len(recipients):
                                time.sleep(delay)

                        except Exception as e:
                            log(f"⚠️ Failed to send to {receiver}: {str(e)}", error=True)
                            continue

            except Exception as e:
                log(f"❌ SMTP Error for {sender}: {str(e)}", error=True)
                continue

        log(f"🎉 Completed! Successfully sent {total_sent}/{len(recipients)} emails")
        return total_sent == len(recipients)

    except Exception as e:
        log(f"🛑 Critical Error: {str(e)}", error=True)
        return False

def create_email_body(receiver_email, smtp_details):
    """Create complete HTML email body with dynamic content"""
    firm_name = random.choice(get_firm_names())
    intro_phrase = get_random_intro_phrase()
    amount = f"${random.uniform(280.50, 1600.50):.2f}"
    payment_method = f"PYPL ****{random.randint(10000, 99999)}"
    full_name = get_random_name()
    transaction_id = f"PP-{random.randint(10000000, 99999999)}"
    transaction_date = datetime.now().strftime("%B %d, %Y %I:%M %p")

    return f"""
    <!DOCTYPE html>
    <html>
    <head>
        <meta charset="UTF-8">
        <title>Transaction Summary</title>
        <style>
            body {{
                font-family: 'Arial', sans-serif;
                line-height: 1.6;
                color: #333;
                max-width: 600px;
                margin: 0 auto;
                padding: 20px;
                background-color: #f9f9f9;
            }}
            .header {{
                text-align: center;
                margin-bottom: 20px;
            }}
            .logo {{
                color: #003087;
                font-size: 24px;
                font-weight: bold;
            }}
            .logo span {{
                color: #009cde;
            }}
            .content {{
                background-color: #fff;
                padding: 20px;
                border-radius: 5px;
                box-shadow: 0 2px 5px rgba(0,0,0,0.1);
            }}
            table {{
                width: 100%;
                border-collapse: collapse;
                margin: 15px 0;
            }}
            th, td {{
                padding: 10px;
                text-align: left;
                border-bottom: 1px solid #ddd;
            }}
            th {{
                background-color: #f2f2f2;
            }}
            .footer {{
                margin-top: 20px;
                font-size: 12px;
                color: #777;
                text-align: center;
            }}
            .watermark {{
                position: absolute;
                opacity: 0.1;
                font-size: 60px;
                transform: rotate(-45deg);
                z-index: -1;
            }}
        </style>
    </head>
    <body>
        <div class="watermark">Transaction</div>
        
        <div class="header">
            <div class="header-text">Payment<span>System</span></div>
            <h2>Transaction Summary</h2>
        </div>
        
        <div class="content">
            <p>Dear Valued Customer,</p>
            
            <p>{intro_phrase} {firm_name}:</p>
            
            <p>We've processed a payment of <strong>{amount}</strong> from your account ending in {payment_method}.</p>
            
            <h3>Transaction Details</h3>
            <table>
                <tr>
                    <th>Transaction ID</th>
                    <td>{transaction_id}</td>
                </tr>
                <tr>
                    <th>Date & Time</th>
                    <td>{transaction_date}</td>
                </tr>
                <tr>
                    <th>Amount</th>
                    <td>{amount}</td>
                </tr>
                <tr>
                    <th>Payment Method</th>
                    <td>{payment_method}</td>
                </tr>
                <tr>
                    <th>Recipient</th>
                    <td>{firm_name}</td>
                </tr>
            </table>
            
            <p>If you didn't authorize this transaction, please contact us immediately at {smtp_details['tfn']}.</p>
            
            <p>Sincerely,<br>
            <strong>{full_name}</strong><br>
            Payment System Support</p>
        </div>
        
        <div class="footer">
            <p>{get_random_address()}</p>
            <p>© {datetime.now().year} Payment System, Inc. All rights reserved.</p>
            <p><a href="#">View in browser</a> | <a href="#">Unsubscribe</a></p>
        </div>
    </body>
    </html>
    """

def get_random_intro_phrase():
    phrases = [
        "Your recent transaction with",
        "Payment confirmation from",
        "Transaction summary for",
        "Receipt for your payment to",
        "Invoice for services from",
        "Billing statement from",
        "Payment notification from"
    ]
    return random.choice(phrases)

def get_random_name():
    first_names = ["James", "Mary", "John", "Patricia", "Robert", "Jennifer", "Michael", "Linda"]
    last_names = ["Smith", "Johnson", "Williams", "Brown", "Jones", "Miller", "Davis"]
    return f"{random.choice(first_names)} {random.choice(last_names)}"

def get_random_address():
    cities = ["San Jose", "Austin", "Chicago", "New York", "Seattle", "Boston"]
    states = ["CA", "TX", "IL", "NY", "WA", "MA"]
    street = f"{random.randint(100, 999)} {random.choice(['Main', 'Oak', 'Pine', 'Maple', 'Cedar'])} St"
    return f"{street}, {random.choice(cities)}, {random.choice(states)} {random.randint(10000, 99999)}"

def get_firm_names():
    return [
        "Global Payments Inc",
        "Digital Commerce Solutions",
        "Online Payment Systems",
        "Secure Transaction Services",
        "E-Payment Technologies",
        "Internet Payment Solutions",
        "Web Commerce Partners"
    ]

# Test code when run directly
if __name__ == "__main__":
    print("Transaction Template Module")
    print("Available functions:")
    print("- generate_email(receiver_email, smtp_details)")
    print("- send_email(recipients, senders, passwords, smtp_server, smtp_port, log)")
    print("\nTemplate test:")
    test_html = generate_email("test@example.com", {
        'server': 'smtp.example.com',
        'port': 587,
        'sender': 'sender@example.com',
        'password': 'password',
        'tfn': "1 (800) 123-4567"
    })
    print(f"Generated email length: {len(test_html)} characters")