import pandas as pd
import numpy as np
from sklearn.ensemble import RandomForestClassifier
import joblib

data = pd.DataFrame({
    "amount": np.random.randint(100, 50000, 1000),
    "location": np.random.randint(0, 2, 1000),
    "fraud": np.random.randint(0, 2, 1000)
})

X = data[["amount", "location"]]
y = data["fraud"]

model = RandomForestClassifier()
model.fit(X, y)

joblib.dump(model, "ml/fraud_model.pkl")

print("Model created")