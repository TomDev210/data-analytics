
import pandas as pd

from sklearn.model_selection import train_test_split
from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import StandardScaler, OneHotEncoder
from sklearn.pipeline import Pipeline
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    classification_report,
    confusion_matrix,
    accuracy_score,
    roc_auc_score
)

# 1. Load dataset
import os

base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
csv_path = os.path.join(base_dir, "datasets", "loan_ml_dataset.csv")

df = pd.read_csv(csv_path)

# 2. Remove unnecessary and leakage columns
X = df.drop(
    columns=[
        "loan_id",
        "customer_id",
        "loan_status",
        "default_flag"
    ]
)

y = df["default_flag"]

# 3. Identify numerical and categorical columns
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

# 4. Preprocessing
preprocessor = ColumnTransformer(
    transformers=[
        ("num", StandardScaler(), numeric_features),
        ("cat", OneHotEncoder(handle_unknown="ignore"), categorical_features)
    ]
)

# 5. Split data
X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.20,
    random_state=42,
    stratify=y
)

# 6. Create ML pipeline
model = Pipeline(
    steps=[
        ("preprocessing", preprocessor),
        ("classifier", LogisticRegression(
            class_weight="balanced",
            max_iter=1000
        ))
    ]
)

# 7. Train model
model.fit(X_train, y_train)

# 8. Predictions
y_pred = model.predict(X_test)
y_prob = model.predict_proba(X_test)[:, 1]

# 9. Evaluation
print("Training Records:", len(X_train))
print("Testing Records:", len(X_test))

print("\nAccuracy:", accuracy_score(y_test, y_pred))

print("\nConfusion Matrix:")
print(confusion_matrix(y_test, y_pred))

print("\nClassification Report:")
print(classification_report(y_test, y_pred, zero_division=0))

print("\nROC-AUC Score:", roc_auc_score(y_test, y_prob))
