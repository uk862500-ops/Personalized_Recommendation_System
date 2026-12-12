
import pandas as pd

products = pd.read_csv("dataset/processed/product_info.csv")

print("Dataset shape:", products.shape)
print("Columns:", products.columns.tolist())
print(products.head())
