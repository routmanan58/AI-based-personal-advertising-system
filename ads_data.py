import sqlite3

# Connect database
conn = sqlite3.connect("ads.db")
cursor = conn.cursor()

# Create users table
cursor.execute("""
CREATE TABLE IF NOT EXISTS users(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT,
    interest TEXT
)
""")

# Create ads table
cursor.execute("""
CREATE TABLE IF NOT EXISTS ads(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    category TEXT,
    ad TEXT
)
""")

# Ads data
ads = [
("technology","Buy Latest Laptop with AI Processor"),
("technology","Best Programming Courses Online"),
("fashion","New Trending Fashion Sale"),
("fashion","Flat 50% Off on Shoes"),
("gaming","Buy Gaming Laptop"),
("gaming","Valorant Skins Offer"),
("finance","Start Forex Trading Today"),
("finance","Invest in Crypto Safely")
]

# Insert ads
cursor.executemany("INSERT INTO ads(category,ad) VALUES (?,?)", ads)

conn.commit()
conn.close()

print("Database Created Successfully")