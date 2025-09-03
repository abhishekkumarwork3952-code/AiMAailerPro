#!/usr/bin/env python3
"""
Script to enhance personalized_data.csv with all dynamic tags
"""

import pandas as pd
import random
import datetime

def enhance_personalized_data():
    """Add all dynamic tags to personalized_data.csv"""
    
    print("🔧 Enhancing personalized_data.csv with dynamic tags...")
    
    # Read existing CSV
    try:
        df = pd.read_csv('personalized_data.csv')
        print(f"✅ Loaded existing CSV with {len(df)} rows")
    except:
        print("❌ No existing CSV found, creating new one")
        df = pd.DataFrame()
    
    # Define data for dynamic tags
    intro_phrases = [
        "Thank you for choosing", "We appreciate your business with", "Your trusted partner",
        "Welcome to", "Thank you for your recent transaction with", "We're pleased to inform you about",
        "Your secure payment partner", "Thank you for using", "We're excited to share",
        "Your reliable financial partner", "Thank you for your business with", "We're delighted to inform you",
        "Your trusted payment solution", "Thank you for selecting", "We're happy to announce",
        "Your secure transaction partner", "Thank you for your purchase with", "We're pleased to confirm",
        "Your reliable payment partner", "Thank you for your order with", "We're excited to confirm"
    ]
    
    firm_names = [
        "PayPal Holdings Inc", "Digital Payments LLC", "Secure Transfers Inc", "Global Payments Corp",
        "Payment Solutions LLC", "Digital Wallet Inc", "Secure Commerce LLC", "Payment Gateway Corp",
        "Digital Finance Inc", "Secure Payments LLC", "Payment Systems Corp", "Digital Commerce Inc",
        "Secure Wallet LLC", "Payment Technologies Corp", "Digital Transfers Inc", "Secure Finance LLC",
        "Payment Solutions Corp", "Digital Systems Inc", "Secure Gateway LLC", "Payment Technologies Inc",
        "Digital Wallet Corp", "Secure Payments Inc", "Payment Gateway LLC", "Digital Finance Corp"
    ]
    
    payment_methods = [
        "PYPL ****1234", "PYPL ****5678", "PYPL ****9012", "PYPL ****3456", "PYPL ****7890",
        "PYPL ****2345", "PYPL ****6789", "PYPL ****0123", "PYPL ****4567", "PYPL ****8901",
        "PYPL ****3456", "PYPL ****7890", "PYPL ****1234", "PYPL ****5678", "PYPL ****9012",
        "PYPL ****3456", "PYPL ****7890", "PYPL ****2345", "PYPL ****6789", "PYPL ****0123"
    ]
    
    full_names = [
        "John Smith", "Sarah Johnson", "Michael Brown", "Emily Davis", "David Wilson",
        "Lisa Anderson", "Robert Taylor", "Jennifer Martinez", "William Garcia", "Amanda Rodriguez",
        "James Lopez", "Michelle Gonzalez", "Christopher Perez", "Stephanie Torres", "Daniel Ramirez",
        "Nicole Campbell", "Matthew Mitchell", "Rebecca Roberts", "Anthony Carter", "Laura Phillips",
        "Kevin Evans", "Ashley Turner", "Steven Parker", "Brittany Edwards", "Timothy Collins",
        "Megan Stewart", "Jeffrey Morris", "Heather Rogers", "Ryan Reed", "Amber Cook"
    ]
    
    addresses = [
        "123 Main St, New York, NY 10001", "456 Oak Ave, Los Angeles, CA 90210",
        "789 Pine Rd, Chicago, IL 60601", "321 Elm St, Houston, TX 77001",
        "654 Maple Dr, Phoenix, AZ 85001", "987 Cedar Ln, Philadelphia, PA 19101",
        "147 Birch Way, San Antonio, TX 78201", "258 Spruce Ct, San Diego, CA 92101",
        "369 Willow Blvd, Dallas, TX 75201", "741 Aspen Pl, San Jose, CA 95101",
        "852 Poplar St, Austin, TX 73301", "963 Sycamore Ave, Jacksonville, FL 32201",
        "159 Magnolia Dr, Fort Worth, TX 76101", "267 Dogwood Ln, Columbus, OH 43201",
        "375 Redwood Way, Charlotte, NC 28201", "483 Sequoia Ct, San Francisco, CA 94101",
        "591 Cypress Blvd, Indianapolis, IN 46201", "699 Juniper Pl, Seattle, WA 98101",
        "807 Hemlock St, Denver, CO 80201", "915 Fir Ave, Washington, DC 20001"
    ]
    
    quotes = [
        "Your only limit is your mind.", "Believe in yourself and all that you are.",
        "You are never too old to set another goal.", "Success is not for the lazy.",
        "Dream big and dare to fail.", "The future belongs to those who believe in the beauty of their dreams.",
        "Success is walking from failure to failure with no loss of enthusiasm.",
        "The only way to do great work is to love what you do.", "Don't watch the clock; do what it does. Keep going.",
        "The best way to predict the future is to create it.", "Your time is limited, don't waste it living someone else's life.",
        "The only limit to our realization of tomorrow is our doubts of today.",
        "Success is not final, failure is not fatal: it is the courage to continue that counts.",
        "The way to get started is to quit talking and begin doing.",
        "It does not matter how slowly you go as long as you do not stop."
    ]
    
    # Add new columns if they don't exist
    new_columns = {
        'intro_phrase': intro_phrases,
        'firm_name': firm_names,
        'payment_method': payment_methods,
        'full_name': full_names,
        'address': addresses,
        'quote': quotes
    }
    
    for col, values in new_columns.items():
        if col not in df.columns:
            # Generate random values for each row
            df[col] = [random.choice(values) for _ in range(len(df))]
            print(f"✅ Added column: {col}")
        else:
            print(f"ℹ️ Column already exists: {col}")
    
    # Save enhanced CSV
    df.to_csv('personalized_data.csv', index=False)
    print(f"✅ Enhanced CSV saved with {len(df)} rows and {len(df.columns)} columns")
    
    # Show sample data
    print("\n📋 Sample data:")
    print(df.head(3).to_string())
    
    return df

if __name__ == "__main__":
    enhance_personalized_data()
