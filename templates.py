import datetime
import random

class EmailTemplates:
    """Email templates for the application"""
    
    def __init__(self):
        self.templates = {
            'paypal_invoice': self.get_paypal_invoice_template(),
            'receipt': self.get_receipt_template(),
            'newsletter': self.get_newsletter_template(),
            'simple_text': self.get_simple_text_template(),
            'complex_layout': self.get_complex_layout_template()
        }
    
    def get_paypal_invoice_template(self):
        """Get PayPal invoice template"""
        return """
        <div class="email-container" style="max-width: 600px; margin: 20px auto; background: #ffffff; padding: 20px; border-radius: 8px; box-shadow: 0 0 10px rgba(0,0,0,0.1);">
            <div class="header" style="text-align: center; margin-bottom: 30px;">
                <h1 style="color: #0070ba; margin: 0;">Invoice</h1>
                <p style="color: #666; margin: 5px 0;">Payment Confirmation</p>
            </div>
            
            <div class="payment-info" style="background: #f8f9fa; padding: 20px; border-radius: 5px; margin-bottom: 20px;">
                <h2 style="color: #28a745; margin: 0 0 10px 0;">Payment Successful!</h2>
                <p style="margin: 5px 0;"><strong>Amount:</strong> $99.99 USD</p>
                <p style="margin: 5px 0;"><strong>Date:</strong> {date}</p>
                <p style="margin: 5px 0;"><strong>Transaction ID:</strong> {transaction_id}</p>
            </div>
            
            <div class="details" style="margin-bottom: 20px;">
                <h3 style="color: #333; border-bottom: 2px solid #0070ba; padding-bottom: 5px;">Transaction Details</h3>
                <table style="width: 100%; border-collapse: collapse; margin-top: 10px;">
                    <tr style="background: #0070ba; color: white;">
                        <th style="padding: 10px; text-align: left;">Description</th>
                        <th style="padding: 10px; text-align: right;">Amount</th>
                    </tr>
                    <tr>
                        <td style="padding: 10px; border-bottom: 1px solid #ddd;">Premium Subscription</td>
                        <td style="padding: 10px; border-bottom: 1px solid #ddd; text-align: right;">$99.99</td>
                    </tr>
                </table>
            </div>
            
            <div class="contact" style="background: #e9ecef; padding: 15px; border-radius: 5px; text-align: center;">
                <p style="margin: 5px 0;"><strong>Need Help?</strong></p>
                <p style="margin: 5px 0;">Contact us at <strong>+1 (888) 653-4650</strong></p>
                <p style="margin: 5px 0; font-size: 12px; color: #666;">You have 24 hours to modify or cancel your request.</p>
            </div>
        </div>
        """
    
    def get_receipt_template(self):
        """Get receipt template"""
        return """
        <div class="email-container" style="max-width: 600px; margin: 20px auto; background: #ffffff; padding: 20px; border-radius: 8px; box-shadow: 0 0 10px rgba(0,0,0,0.1);">
            <div class="header" style="text-align: center; margin-bottom: 30px;">
                <h1 style="color: #333; margin: 0;">Store Receipt</h1>
                <p style="color: #666; margin: 5px 0;">Thank you for your purchase!</p>
            </div>
            
            <div class="receipt-info" style="margin-bottom: 20px;">
                <p style="margin: 5px 0;"><strong>Date:</strong> {date}</p>
                <p style="margin: 5px 0;"><strong>Receipt #:</strong> {receipt_number}</p>
                <p style="margin: 5px 0;"><strong>Customer:</strong> {customer_name}</p>
            </div>
            
            <div class="items" style="margin-bottom: 20px;">
                <h3 style="color: #333; border-bottom: 2px solid #28a745; padding-bottom: 5px;">Items Purchased</h3>
                <table style="width: 100%; border-collapse: collapse; margin-top: 10px;">
                    <tr style="background: #28a745; color: white;">
                        <th style="padding: 10px; text-align: left;">Item</th>
                        <th style="padding: 10px; text-align: center;">Qty</th>
                        <th style="padding: 10px; text-align: right;">Price</th>
                    </tr>
                    <tr>
                        <td style="padding: 10px; border-bottom: 1px solid #ddd;">Product Name</td>
                        <td style="padding: 10px; border-bottom: 1px solid #ddd; text-align: center;">1</td>
                        <td style="padding: 10px; border-bottom: 1px solid #ddd; text-align: right;">$49.99</td>
                    </tr>
                </table>
            </div>
            
            <div class="total" style="text-align: right; font-size: 18px; font-weight: bold; color: #28a745;">
                <p style="margin: 5px 0;">Total: $49.99</p>
            </div>
            
            <div class="footer" style="text-align: center; margin-top: 30px; padding-top: 20px; border-top: 1px solid #ddd;">
                <p style="margin: 5px 0; color: #666;">Thank you for shopping with us!</p>
                <p style="margin: 5px 0; font-size: 12px; color: #999;">Keep this receipt for your records.</p>
            </div>
        </div>
        """
    
    def get_newsletter_template(self):
        """Get newsletter template"""
        return """
        <div class="email-container" style="max-width: 600px; margin: 20px auto; background: #ffffff; padding: 20px; border-radius: 8px; box-shadow: 0 0 10px rgba(0,0,0,0.1);">
            <div class="header" style="text-align: center; margin-bottom: 30px;">
                <h1 style="color: #0070ba; margin: 0;">Weekly Newsletter</h1>
                <p style="color: #666; margin: 5px 0;">Stay updated with the latest news and updates</p>
            </div>
            
            <div class="content" style="margin-bottom: 20px;">
                <h2 style="color: #333; margin: 20px 0;">Featured Article</h2>
                <p style="line-height: 1.6; color: #555; margin-bottom: 15px;">
                    Lorem ipsum dolor sit amet, consectetur adipiscing elit. Sed do eiusmod tempor incididunt ut labore et dolore magna aliqua.
                </p>
                
                <div style="background: #f8f9fa; padding: 15px; border-radius: 5px; margin: 20px 0;">
                    <h3 style="color: #0070ba; margin: 0 0 10px 0;">Quick Tips</h3>
                    <ul style="margin: 0; padding-left: 20px;">
                        <li style="margin: 5px 0;">Tip 1: Lorem ipsum dolor sit amet</li>
                        <li style="margin: 5px 0;">Tip 2: Consectetur adipiscing elit</li>
                        <li style="margin: 5px 0;">Tip 3: Sed do eiusmod tempor</li>
                    </ul>
                </div>
            </div>
            
            <div class="cta" style="text-align: center; margin: 30px 0;">
                <button style="background: #0070ba; color: white; padding: 12px 30px; border: none; border-radius: 5px; font-size: 16px; cursor: pointer;">
                    Read More
                </button>
            </div>
            
            <div class="footer" style="text-align: center; margin-top: 30px; padding-top: 20px; border-top: 1px solid #ddd;">
                <p style="margin: 5px 0; color: #666;">Don't want to receive these emails?</p>
                <p style="margin: 5px 0;"><a href="#" style="color: #0070ba;">Unsubscribe</a></p>
            </div>
        </div>
        """
    
    def get_simple_text_template(self):
        """Get simple text template"""
        return """
        <div class="email-container" style="max-width: 600px; margin: 20px auto; background: #ffffff; padding: 20px; border-radius: 8px; box-shadow: 0 0 10px rgba(0,0,0,0.1);">
            <div class="content" style="line-height: 1.6; color: #333;">
                <h1 style="color: #0070ba; margin-bottom: 20px;">Simple Email Template</h1>
                
                <p style="margin-bottom: 15px;">
                    This is a simple email template that can be used for various purposes. 
                    It includes basic styling and formatting.
                </p>
                
                <p style="margin-bottom: 15px;">
                    You can customize this template by adding your own content, 
                    changing colors, or modifying the layout to suit your needs.
                </p>
                
                <div style="background: #f8f9fa; padding: 15px; border-radius: 5px; margin: 20px 0;">
                    <h3 style="color: #333; margin: 0 0 10px 0;">Important Information</h3>
                    <p style="margin: 0; color: #555;">
                        This is an important message that needs to stand out from the rest of the content.
                    </p>
                </div>
                
                <p style="margin-bottom: 15px;">
                    Feel free to modify this template and use it for your email campaigns.
                </p>
            </div>
        </div>
        """
    
    def get_complex_layout_template(self):
        """Get complex layout template"""
        return """
        <div class="email-container" style="max-width: 600px; margin: 20px auto; background: #ffffff; padding: 20px; border-radius: 8px; box-shadow: 0 0 10px rgba(0,0,0,0.1);">
            <div class="header" style="background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); color: white; padding: 30px; border-radius: 8px 8px 0 0; margin: -20px -20px 30px -20px; text-align: center;">
                <h1 style="margin: 0; font-size: 28px;">Complex Layout Template</h1>
                <p style="margin: 10px 0 0 0; opacity: 0.9;">Advanced styling and layout</p>
            </div>
            
            <div class="main-content" style="display: flex; gap: 20px; margin-bottom: 30px;">
                <div class="left-column" style="flex: 1;">
                    <h2 style="color: #333; margin-bottom: 15px;">Left Column</h2>
                    <p style="line-height: 1.6; color: #555; margin-bottom: 10px;">
                        This is the left column content. You can add any information here.
                    </p>
                    <ul style="margin: 0; padding-left: 20px; color: #555;">
                        <li style="margin: 5px 0;">Feature 1</li>
                        <li style="margin: 5px 0;">Feature 2</li>
                        <li style="margin: 5px 0;">Feature 3</li>
                    </ul>
                </div>
                
                <div class="right-column" style="flex: 1;">
                    <h2 style="color: #333; margin-bottom: 15px;">Right Column</h2>
                    <div style="background: #e8f5e8; border: 2px solid #28a745; border-radius: 8px; padding: 15px; text-align: center;">
                        <h3 style="color: #28a745; margin: 0 0 10px 0;">Special Offer</h3>
                        <p style="margin: 0; color: #155724;">
                            Get 20% off on your next purchase!
                        </p>
                    </div>
                </div>
            </div>
            
            <div class="stats" style="display: flex; gap: 15px; margin-bottom: 30px;">
                <div style="flex: 1; background: #f8f9fa; padding: 20px; border-radius: 5px; text-align: center;">
                    <h3 style="color: #0070ba; margin: 0; font-size: 24px;">100+</h3>
                    <p style="margin: 5px 0; color: #666;">Happy Customers</p>
                </div>
                <div style="flex: 1; background: #f8f9fa; padding: 20px; border-radius: 5px; text-align: center;">
                    <h3 style="color: #28a745; margin: 0; font-size: 24px;">50+</h3>
                    <p style="margin: 5px 0; color: #666;">Projects Completed</p>
                </div>
                <div style="flex: 1; background: #f8f9fa; padding: 20px; border-radius: 5px; text-align: center;">
                    <h3 style="color: #ffc107; margin: 0; font-size: 24px;">5★</h3>
                    <p style="margin: 5px 0; color: #666;">Average Rating</p>
                </div>
            </div>
            
            <div class="cta-section" style="text-align: center; margin: 30px 0;">
                <h2 style="color: #333; margin-bottom: 15px;">Ready to Get Started?</h2>
                <button style="background: #0070ba; color: white; padding: 15px 40px; border: none; border-radius: 5px; font-size: 18px; cursor: pointer; margin: 0 10px;">
                    Get Started
                </button>
                <button style="background: transparent; color: #0070ba; padding: 15px 40px; border: 2px solid #0070ba; border-radius: 5px; font-size: 18px; cursor: pointer; margin: 0 10px;">
                    Learn More
                </button>
            </div>
            
            <div class="footer" style="background: #f8f9fa; padding: 20px; border-radius: 0 0 8px 8px; margin: 30px -20px -20px -20px; text-align: center;">
                <p style="margin: 5px 0; color: #666;">© 2024 Your Company. All rights reserved.</p>
                <p style="margin: 5px 0;">
                    <a href="#" style="color: #0070ba; margin: 0 10px;">Privacy Policy</a>
                    <a href="#" style="color: #0070ba; margin: 0 10px;">Terms of Service</a>
                    <a href="#" style="color: #0070ba; margin: 0 10px;">Contact Us</a>
                </p>
            </div>
        </div>
        """
    
    def get_template(self, template_name):
        """Get template by name"""
        return self.templates.get(template_name, self.templates['simple_text'])
    
    def get_all_templates(self):
        """Get all available templates"""
        return list(self.templates.keys())
    
    def process_template(self, template_name, **kwargs):
        """Process template with variables"""
        template = self.get_template(template_name)
        
        # Add default values
        defaults = {
            'date': datetime.datetime.now().strftime('%B %d, %Y'),
            'transaction_id': f"TXN{random.randint(100000, 999999)}",
            'receipt_number': f"RCP{random.randint(100000, 999999)}",
            'customer_name': 'Customer Name'
        }
        
        # Update with provided values
        defaults.update(kwargs)
        
        # Replace placeholders
        for key, value in defaults.items():
            template = template.replace(f"{{{key}}}", str(value))
        
        return template
    
    def create_custom_template(self, html_content):
        """Create a custom template from HTML content"""
        return f"""
        <div class="email-container" style="max-width: 600px; margin: 20px auto; background: #ffffff; padding: 20px; border-radius: 8px; box-shadow: 0 0 10px rgba(0,0,0,0.1);">
            {html_content}
        </div>
        """
