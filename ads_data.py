"""Initialize the local development database with the sample advertisements.

Run with: python ads_data.py
For Vercel, the application initializes the configured PostgreSQL schema on first use.
"""
from app import init_db

if __name__ == "__main__":
    init_db()
    print("Database initialized successfully.")
