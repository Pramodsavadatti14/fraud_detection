import joblib
import os

model = None

if os.path.exists("ml/fraud_model.pkl"):
    model = joblib.load("ml/fraud_model.pkl")
else:
    print("Model not found, using fallback")

def detect_fraud(data):
    if model:
        amount = data['amount']
        location = 1 if data['location'] != "India" else 0
        prediction = model.predict([[amount, location]])
        return bool(prediction[0])
    else:
        return data['amount'] > 30000