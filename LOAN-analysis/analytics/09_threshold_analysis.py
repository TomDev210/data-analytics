
import os
import pandas as pd

from sklearn.model_selection import train_test_split
from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import StandardScaler, OneHotEncoder
from sklearn.pipeline import Pipeline
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import confusion_matrix, classification_report

# Load dataset
base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
csv_path = os.path.join(base_dir, "datasets", "loan_ml_dataset.csv")

df = pd.read_csv(csv_path)

# Features and target
X = df.drop(columns=[
    "loan_id",
    "customer_id",
    "loan_status",
    "default_flag"
])

y = df["default_flag"]

# Feature columns
numeric_features = [
    "age", "income", "loan_amount",
    "interest_rate", "tenure_months", "disbursed_year"
]

categorical_features = ["city", "employment_type"]

# Preprocessing
preprocessor = ColumnTransformer([
    ("num", StandardScaler(), numeric_features),
    ("cat", OneHotEncoder(handle_unknown="ignore"), categorical_features)
])

# Split dataset
X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.20,
    random_state=42,
    stratify=y
)

# Train Random Forest
model = Pipeline([
    ("preprocessing", preprocessor),
    ("classifier", RandomForestClassifier(
        n_estimators=200,
        class_weight="balanced",
        random_state=42
    ))
])

model.fit(X_train, y_train)

# Get default probabilities
probabilities = model.predict_proba(X_test)[:, 1]

# Compare thresholds
for threshold in [0.05, 0.10, 0.20, 0.30, 0.50]:

    predictions = (probabilities >= threshold).astype(int)

    print("\nThreshold:", threshold)

    print("Confusion Matrix:")
    print(confusion_matrix(y_test, predictions))

    print("\nClassification Report:")
    print(classification_report(
        y_test,
        predictions,
        zero_division=0
    ))
