
import os
import pandas as pd
import joblib

from sklearn.model_selection import train_test_split
from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import StandardScaler, OneHotEncoder
from sklearn.pipeline import Pipeline
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import RandomForestClassifier

# Project paths
base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

csv_path = os.path.join(base_dir, "datasets", "loan_ml_dataset.csv")
model_dir = os.path.join(base_dir, "models")

os.makedirs(model_dir, exist_ok=True)

# Load dataset
df = pd.read_csv(csv_path)

# Separate features and target
X = df.drop(columns=[
    "loan_id",
    "customer_id",
    "loan_status",
    "default_flag"
])

y = df["default_flag"]

# Feature columns
numeric_features = [
    "age",
    "income",
    "loan_amount",
    "interest_rate",
    "tenure_months",
    "disbursed_year"
]

categorical_features = [
    "city",
    "employment_type"
]

# Preprocessing
preprocessor = ColumnTransformer([
    ("num", StandardScaler(), numeric_features),
    ("cat", OneHotEncoder(handle_unknown="ignore"), categorical_features)
])

# Split data
X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.20,
    random_state=42,
    stratify=y
)

# Define algorithms
models = {
    "logistic_regression": LogisticRegression(
        class_weight="balanced",
        max_iter=1000
    ),

    "random_forest": RandomForestClassifier(
        n_estimators=200,
        class_weight="balanced",
        random_state=42
    )
}

# Train and save
for name, classifier in models.items():

    pipeline = Pipeline([
        ("preprocessing", preprocessor),
        ("classifier", classifier)
    ])

    pipeline.fit(X_train, y_train)

    model_path = os.path.join(model_dir, name + ".pkl")

    joblib.dump(pipeline, model_path)

    print(name, "saved successfully!")
    print("Location:", model_path)

print("\nBoth models saved successfully!")
