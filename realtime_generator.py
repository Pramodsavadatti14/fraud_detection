import time
import random
from datetime import datetime, UTC

from app import app
from models.db import db, Transaction
from fraud.fraud_logic import detect_fraud

# 🌍 Locations with coordinates
locations = [
    # INDIA cities
    {"name": "Bangalore", "lat": 12.9716, "lng": 77.5946},
    {"name": "Mumbai", "lat": 19.0760, "lng": 72.8777},
    {"name": "Delhi", "lat": 28.7041, "lng": 77.1025},
    {"name": "Hyderabad", "lat": 17.3850, "lng": 78.4867},
    {"name": "Chennai", "lat": 13.0827, "lng": 80.2707},

    # US
    {"name": "New York", "lat": 40.7128, "lng": -74.0060},
    {"name": "California", "lat": 36.7783, "lng": -119.4179},

    # UK
    {"name": "London", "lat": 51.5074, "lng": -0.1278},

    # Other countries
    {"name": "Dubai", "lat": 25.2048, "lng": 55.2708},
    {"name": "Singapore", "lat": 1.3521, "lng": 103.8198},
]


def generate_transaction():
    # 👉 Pick one location object
    loc = random.choice(locations)

    # 👉 Prepare transaction data (IMPORTANT FIX)
    data = {
        "user_id": 1,
        "amount": random.randint(1000, 50000),
        "location": loc["name"],   # ✔ only string
        "lat": loc["lat"],         # ✔ separate fields
        "lng": loc["lng"]
    }

    # 🔍 Fraud prediction
    is_fraud = detect_fraud(data)

    # 💾 Save to DB
    txn = Transaction(
        user_id=data["user_id"],
        amount=data["amount"],
        location=data["location"],
        lat=data["lat"],
        lng=data["lng"],
        is_fraud=is_fraud,
        timestamp=datetime.now(UTC)   # ✔ fixed time warning
    )

    db.session.add(txn)
    db.session.commit()

    print(f"Generated: {data} -> Fraud: {is_fraud}")


if __name__ == "__main__":
    with app.app_context():
        while True:
            generate_transaction()
            time.sleep(random.randint(1, 3))  # realistic delay