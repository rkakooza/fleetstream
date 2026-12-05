import pandas as pd

df = pd.read_parquet("data/raw/yellow_tripdata_2026-01.parquet")

data_sample = df.sample(n=25_000,random_state=42)

output_path = "data/sample/yellow_tripdata_2026-01_sample.parquet"

data_sample.to_parquet(output_path, index=False)

print(f"Source rows: {len(df):,}")
print(f"Sample rows: {len(data_sample):,}")
print(f"Output: {output_path}")
