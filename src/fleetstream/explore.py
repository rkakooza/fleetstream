import pandas as pd

df = pd.read_parquet("data/raw/yellow_tripdata_2026-01.parquet")

print(f"Number of Rows: {len(df)}")
print(f"\nNumber of Columns: {len(df.columns)}")
print(f"\nNull Value Counts:\n{df.isnull().sum()}")

columns = [
    "trip_distance",
    "fare_amount",
    "total_amount",
]
print(f"\nStatistics:\n{df[columns].agg(['mean','median', 'min','max'])}")

print(f"\nCount: {df['passenger_count'].value_counts(dropna=False).sort_index()}")

print(f"\nCount: {df['payment_type'].value_counts(dropna=False).sort_index()}")

print(f"\nTrip Distance == 0: {(df['trip_distance']== 0).sum()}")
print(f"\nTrip Distance > 100: {(df['trip_distance']> 100).sum()}")
print(f"\nFare Amount < 0: {(df['fare_amount'] < 0).sum()}")
print(f"\nTotal Amount < 0: {(df['total_amount'] < 0).sum()}")
print(f"\nPassenger Count == 0: {(df['passenger_count'] == 0).sum()}")
print(f"\nPassenger Count Missing: {df['passenger_count'].isna().sum()}")



df["tpep_pickup_datetime"] = pd.to_datetime(df["tpep_pickup_datetime"])
df["tpep_dropoff_datetime"] = pd.to_datetime(df["tpep_dropoff_datetime"])

df["duration"] = (
    df["tpep_dropoff_datetime"] - df["tpep_pickup_datetime"]
)

df["dropoff_before_pickup"] = (
    df["tpep_dropoff_datetime"] < df["tpep_pickup_datetime"]
)

df["duration_over_24_hours"] = (df["duration"] > pd.Timedelta(hours=24))


print(f"\nTrips with dropoff before pickup: {df['dropoff_before_pickup'].sum()}")
print(f"\nTrips over 24 Hours: {df['duration_over_24_hours'].sum()}")


amounts_compare_one = ((df["fare_amount"] < 0) & (df["total_amount"] < 0)).sum()
print(f"\nFare and Total Amounts Less than 0: {amounts_compare_one}")

amounts_compare_two = ((df["fare_amount"] < 0) & (df["total_amount"] >= 0)).sum()
print(f"\nFare < 0 BUT Total >=0: {amounts_compare_two}")

zero_distance_compare_one = ((df["trip_distance"] == 0) & (df["fare_amount"]== 0)).sum()
print(f"\nZero-distance trips with fare_amount == 0: {zero_distance_compare_one}")

zero_distance_compare_two = ((df["trip_distance"] == 0) & (df["fare_amount"] > 0)).sum()
print(f"\nZero-distance trips with fare_amount > 0: {zero_distance_compare_two}")

trip_distance_greater_than_100 = ((df["trip_distance"] > 100) & (df["passenger_count"].isna())).sum()
print(f"\nTrip Distance > 100 within the 1,088,058 Missing Passenger Population: {trip_distance_greater_than_100}")

# Condition                         Treatment          Reason

# passenger_count IS NULL           Accept/flag         Common source pattern; not essential to identify a trip
# passenger_count == 0              Suspicious          Unusual but insufficient evidence to reject
# trip_distance == 0                Suspicious          Many still have legitimate-looking charges
# trip_distance > 100               Suspicious          Extreme values exist and cluster with missing metadata
# fare_amount < 0                   Suspicious          Financial fields usually move negative together
# total_amount < 0                  Suspicious          Could represent source/accounting semantics
# duration > 24h                    Suspicious          Highly unusual, but semantics not yet established
# dropoff < pickup                  Invalid candidate   Violates chronological ordering
