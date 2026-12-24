
import os
import joblib
import pandas as pd

# Project path
base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

model_path = os.path.join(
    base_dir,
    "models",
    "random_forest.pkl"
)

# Load saved model
model = joblib.load(model_path)

print("BANK LOAN DEFAULT PREDICTION SYSTEM")
print("-" * 40)

# Get loan details
age = int(input("Enter customer age: "))
income = float(input("Enter annual income: "))
city = input("Enter city: ")
employment = input("Enter employment type: ")
loan_amount = float(input("Enter loan amount: "))
interest_rate = float(input("Enter interest rate: "))
tenure = int(input("Enter loan tenure in months: "))
year = int(input("Enter disbursement year: "))

# Prepare input
new_loan = pd.DataFrame([{
    "age": age,
    "income": income,
    "city": city,
    "employment_type": employment,
    "loan_amount": loan_amount,
    "interest_rate": interest_rate,
    "tenure_months": tenure,
    "disbursed_year": year
}])

# Predict
prediction = model.predict(new_loan)[0]
probability = model.predict_proba(new_loan)[0][1]

print("\nPREDICTION RESULT")
print("-" * 40)

print("Default Probability:", round(probability * 100, 2), "%")

if prediction == 1:
    print("Predicted Status: Potential Default")
else:
    print("Predicted Status: Non-Default")

print("\nNote: This is an experimental model, not a real credit decision.")
