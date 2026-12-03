
import pandas as pd

# Load the email dataset
df = pd.read_csv("dataset/emails.csv")

print("\n========== DATASET INFORMATION ==========")

print("\n1. Dataset Shape:")
print(df.shape)

print("\n2. Column Names:")
print(df.columns.tolist())

print("\n3. First 5 Records:")
print(df.head())

print("\n4. Missing Values:")
print(df.isnull().sum())

print("\n5. Dataset Information:")
print(df.info())

print("\n========== INSPECTION COMPLETED ==========")
