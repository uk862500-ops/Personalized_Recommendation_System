
import pandas as pd
from pathlib import Path

base_dir = Path(__file__).resolve().parent.parent
file_path = base_dir / "dataset" / "processed" / "train_interactions.csv"

df = pd.read_csv(file_path)

print("Dataset shape:", df.shape)
print("Columns:", df.columns.tolist())
print(df.head())
print("\nUnique customers:", df["visitorid"].nunique())
print("Unique products:", df["itemid"].nunique())
