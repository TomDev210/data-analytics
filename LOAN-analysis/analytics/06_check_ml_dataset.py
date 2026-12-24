import pandas as pd
import os

base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

csv_path = os.path.join(
    base_dir,
    "datasets",
    "loan_ml_dataset.csv"
)

print("Looking for file:", csv_path)

df = pd.read_csv(csv_path)

print("\nDataset Shape:", df.shape)

print("\nFirst 5 Records:")
print(df.head())

print("\nMissing Values:")
print(df.isnull().sum())

print("\nDefault Distribution:")
print(df["default_flag"].value_counts())

print("\nDefault Percentage:")
print(df["default_flag"].value_counts(normalize=True) * 100)