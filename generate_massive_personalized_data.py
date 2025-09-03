#!/usr/bin/env python3
"""
Massive Personalized Data Generator
Creates 10,000 entries with NAME, ADDRESS, PRICE, and STATEMENT tags
"""

import csv
import random
import datetime
from faker import Faker

# Initialize Faker for generating realistic data
fake = Faker()

def generate_names():
    """Generate a list of realistic names"""
    names = []
    for _ in range(10000):
        names.append(fake.name())
    return names

def generate_addresses():
    """Generate a list of realistic addresses"""
    addresses = []
    for _ in range(10000):
        address = fake.address().replace('\n', ', ')
        addresses.append(address)
    return addresses

def generate_prices():
    """Generate random prices between $198.76 and $1287.87"""
    prices = []
    for _ in range(10000):
        price = round(random.uniform(198.76, 1287.87), 2)
        prices.append(f"${price:.2f}")
    return prices

def generate_statements():
    """Generate AI-like statements about orders"""
    statements = [
        "Your recent order has been processed successfully and is ready for shipment.",
        "We've received your order and it's currently being prepared for delivery.",
        "Your purchase has been confirmed and will be shipped within 24 hours.",
        "Thank you for your order! It's been processed and is in our fulfillment queue.",
        "Your order has been received and is being prepared for immediate shipment.",
        "We've successfully processed your order and it's now in our shipping pipeline.",
        "Your purchase has been confirmed and will be delivered to your address soon.",
        "Order received and confirmed! Your items are being prepared for shipment.",
        "Your order has been successfully placed and is being processed for delivery.",
        "We've received your order and it's currently in our fulfillment process.",
        "Your purchase has been confirmed and will be shipped to your address.",
        "Order processed successfully! Your items are being prepared for shipment.",
        "Your order has been received and is now in our shipping queue.",
        "We've confirmed your order and it's being prepared for immediate delivery.",
        "Your purchase has been processed and will be shipped within 24-48 hours.",
        "Order received! Your items are being prepared for shipment to your address.",
        "Your order has been successfully placed and is in our fulfillment system.",
        "We've processed your order and it's now being prepared for delivery.",
        "Your purchase has been confirmed and will be shipped to your location.",
        "Order received and confirmed! Your items are being prepared for shipment."
    ]
    
    generated_statements = []
    for _ in range(10000):
        statement = random.choice(statements)
        # Add some variation
        if random.random() < 0.3:
            statement += " We appreciate your business!"
        elif random.random() < 0.2:
            statement += " Thank you for choosing us!"
        generated_statements.append(statement)
    
    return generated_statements

def generate_dates():
    """Generate random dates for the next 30 days"""
    dates = []
    start_date = datetime.datetime.now()
    for _ in range(10000):
        random_days = random.randint(0, 30)
        random_hours = random.randint(0, 23)
        random_minutes = random.randint(0, 59)
        
        date = start_date + datetime.timedelta(
            days=random_days,
            hours=random_hours,
            minutes=random_minutes
        )
        dates.append(date.strftime("%B %d, %Y %I:%M %p"))
    
    return dates

def generate_emails():
    """Generate realistic email addresses"""
    emails = []
    domains = ['gmail.com', 'yahoo.com', 'hotmail.com', 'outlook.com', 'aol.com', 
               'icloud.com', 'protonmail.com', 'mail.com', 'live.com', 'msn.com']
    
    for _ in range(10000):
        name = fake.name().lower().replace(' ', '')
        domain = random.choice(domains)
        email = f"{name}{random.randint(1, 999)}@{domain}"
        emails.append(email)
    
    return emails

def main():
    print("🚀 Generating 10,000 personalized data entries...")
    
    # Generate all data
    print("📝 Generating names...")
    names = generate_names()
    
    print("🏠 Generating addresses...")
    addresses = generate_addresses()
    
    print("💰 Generating prices...")
    prices = generate_prices()
    
    print("💬 Generating statements...")
    statements = generate_statements()
    
    print("📅 Generating dates...")
    dates = generate_dates()
    
    print("📧 Generating emails...")
    emails = generate_emails()
    
    # Create CSV file
    filename = "personalized_data_10k.csv"
    print(f"💾 Saving to {filename}...")
    
    with open(filename, 'w', newline='', encoding='utf-8') as csvfile:
        fieldnames = ['email', 'name', 'address', 'price', 'statement', 'date']
        writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
        
        writer.writeheader()
        
        for i in range(10000):
            writer.writerow({
                'email': emails[i],
                'name': names[i],
                'address': addresses[i],
                'price': prices[i],
                'statement': statements[i],
                'date': dates[i]
            })
            
            # Progress indicator
            if (i + 1) % 1000 == 0:
                print(f"✅ Generated {i + 1:,} entries...")
    
    print(f"🎉 Successfully generated {len(names):,} personalized data entries!")
    print(f"📁 File saved as: {filename}")
    
    # Show sample data
    print("\n📋 Sample data:")
    print("=" * 80)
    for i in range(5):
        print(f"Email: {emails[i]}")
        print(f"Name: {names[i]}")
        print(f"Address: {addresses[i]}")
        print(f"Price: {prices[i]}")
        print(f"Statement: {statements[i]}")
        print(f"Date: {dates[i]}")
        print("-" * 80)
    
    print(f"\n📊 Total entries: {len(names):,}")
    print(f"📁 File: {filename}")
    print("✅ Ready to use with #NAME#, #ADDRESS#, #PRICE#, and #STATEMENT# tags!")

if __name__ == "__main__":
    main()
