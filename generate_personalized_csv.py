import csv
import random
from datetime import datetime, timedelta

# 1000+ US names (sample pool, can be expanded)
us_names = [
    "James Smith", "Mary Johnson", "John Williams", "Patricia Brown", "Robert Jones", "Jennifer Garcia", "Michael Miller", "Linda Davis", "William Rodriguez", "Elizabeth Martinez",
    "David Hernandez", "Barbara Lopez", "Richard Gonzalez", "Susan Wilson", "Joseph Anderson", "Jessica Thomas", "Thomas Taylor", "Sarah Moore", "Charles Jackson", "Karen Martin",
    # ... (add more names for a bigger pool)
]
# Expand to 1000+ by repeating and shuffling
while len(us_names) < 1000:
    us_names += [name + f" {random.randint(1, 999)}" for name in us_names]
    us_names = list(set(us_names))
    random.shuffle(us_names)
us_names = us_names[:1000]

# Generate random prices
prices = [f"${random.uniform(299.98, 999.89):.2f}" for _ in range(1000)]

# Generate random dates in various formats
formats = [
    "%B %d, %Y", "%m/%d/%Y", "%d-%b-%Y", "%Y-%m-%d", "%b %d, %Y", "%d/%m/%Y", "%A, %B %d, %Y"
]
base_date = datetime.now() - timedelta(days=365)
dates = [
    (base_date + timedelta(days=random.randint(0, 365))).strftime(random.choice(formats))
    for _ in range(1000)
]

# Generate dummy emails
def make_email(name):
    base = name.lower().replace(' ', '.')
    return f"{base}@example.com"
emails = [make_email(name) for name in us_names]

# Write CSV
with open('personalized_data.csv', 'w', newline='', encoding='utf-8') as f:
    writer = csv.writer(f)
    writer.writerow(['email', 'name', 'price', 'date'])
    for i in range(1000):
        writer.writerow([emails[i], us_names[i], prices[i], dates[i]])

print("CSV generated: personalized_data.csv") 