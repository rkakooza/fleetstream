import hashlib

import pandas as pd


def calculate_file_hash(source_file_path: str) -> str:
    """Calculate the SHA-256 digest of a source file."""
    with open(source_file_path, "rb") as source_file:
        file_digest = hashlib.file_digest(source_file, "sha256")

    source_file_hash = file_digest.hexdigest()

    return source_file_hash


def generate_trip_id(
    pickup_datetime: pd.Timestamp,
    dropoff_datetime: pd.Timestamp,
    pickup_location_id: int,
    dropoff_location_id: int,
) -> str:
    """Generate a deterministic candidate logical trip identifier."""
    identity_fields = [
        pickup_datetime.isoformat(timespec="microseconds"),
        dropoff_datetime.isoformat(timespec="microseconds"),
        str(pickup_location_id),
        str(dropoff_location_id),
    ]

    identity_payload = "||".join(identity_fields)
    encoded_identity = identity_payload.encode("utf-8")
    trip_id = hashlib.sha256(encoded_identity).hexdigest()

    return trip_id


def generate_record_id(
    source_file_hash: str,
    source_row_number: int,
) -> str:
    """Generate a deterministic identifier for a source observation."""
    identity_payload = source_file_hash + "||" + str(source_row_number)
    encoded_identity = identity_payload.encode("utf-8")
    record_id = hashlib.sha256(encoded_identity).hexdigest()

    return record_id


def transform_trips(
    source_df: pd.DataFrame,
    source_file_hash: str,
) -> pd.DataFrame:
    """Normalize TLC trip records and add provenance and deterministic IDs."""
    transformed_df = source_df[
        [
            "source_row_number",
            "VendorID",
            "tpep_pickup_datetime",
            "tpep_dropoff_datetime",
            "passenger_count",
            "trip_distance",
            "RatecodeID",
            "store_and_fwd_flag",
            "PULocationID",
            "DOLocationID",
            "payment_type",
            "fare_amount",
            "extra",
            "mta_tax",
            "tip_amount",
            "tolls_amount",
            "improvement_surcharge",
            "total_amount",
            "congestion_surcharge",
            "Airport_fee",
            "cbd_congestion_fee",
        ]
    ].rename(
        columns={
            "tpep_pickup_datetime": "pickup_datetime",
            "tpep_dropoff_datetime": "dropoff_datetime",
            "PULocationID": "pickup_location_id",
            "DOLocationID": "dropoff_location_id",
            "VendorID": "vendor_id",
            "RatecodeID": "rate_code_id",
            "Airport_fee": "airport_fee",
        }
    ).copy()

    transformed_df["trip_id"] = transformed_df.apply(
        lambda row: generate_trip_id(
            row["pickup_datetime"],
            row["dropoff_datetime"],
            row["pickup_location_id"],
            row["dropoff_location_id"],
        ),
        axis=1,
    )

    transformed_df["record_id"] = transformed_df[
        "source_row_number"
    ].apply(
        lambda source_row_number: generate_record_id(
            source_file_hash,
            source_row_number,
        )
    )
    transformed_df.insert(
        loc=1,
        column="source_file_hash",
        value=source_file_hash,
    )

    return transformed_df


def main() -> None:
    """Execute the development transformation and diagnostic checks."""
    source_file_path = (
        "data/sample/yellow_tripdata_2026-01_sample.parquet"
    )

    source_df = pd.read_parquet(source_file_path)

    source_df["source_row_number"] = range(len(source_df))

    source_file_hash = calculate_file_hash(source_file_path)

    transformed_df = transform_trips(
        source_df,
        source_file_hash,
    )

    # Transformation diagnostics
    print(transformed_df.head())
    print(transformed_df.columns)
    print(transformed_df.shape)

    print(f"Rows: {len(transformed_df):,}")
    print(
        f"Missing trip IDs: "
        f"{transformed_df['trip_id'].isna().sum():,}"
    )
    print(
        f"Duplicate trip IDs: "
        f"{transformed_df['trip_id'].duplicated().sum():,}"
    )
    print(
        f"Unique trip IDs: "
        f"{transformed_df['trip_id'].nunique():,}"
    )
    print(
        f"Missing record IDs: "
        f"{transformed_df['record_id'].isna().sum():,}"
    )
    print(
        f"Duplicate record IDs: "
        f"{transformed_df['record_id'].duplicated().sum():,}"
    )
    print(
        f"Unique record IDs: "
        f"{transformed_df['record_id'].nunique():,}"
    )

    baseline_record_ids = transformed_df.set_index(
        "source_row_number"
    )["record_id"]

    # Sorting-invariance check
    sorted_source_df = source_df.sort_values(
        "tpep_pickup_datetime"
    )

    sorted_transformed_df = transform_trips(
        sorted_source_df,
        source_file_hash,
    )

    sorted_record_ids = sorted_transformed_df.set_index(
        "source_row_number"
    )["record_id"]

    print(
        "Record IDs stable after sorting:",
        baseline_record_ids.sort_index().equals(
            sorted_record_ids.sort_index()
        ),
    )

    # Filtering-invariance check
    filtered_source_df = source_df[
        source_df["fare_amount"] > 0
    ].copy()

    filtered_transformed_df = transform_trips(
        filtered_source_df,
        source_file_hash,
    )

    filtered_record_ids = filtered_transformed_df.set_index(
        "source_row_number"
    )["record_id"]

    expected_record_ids = baseline_record_ids.loc[
        filtered_record_ids.index
    ]

    print(
        "Record IDs stable after filtering:",
        expected_record_ids.equals(filtered_record_ids),
    )

    print(f"Original records: {len(source_df):,}")
    print(f"Filtered records: {len(filtered_source_df):,}")
    print(
        f"Removed records: "
        f"{len(source_df) - len(filtered_source_df):,}"
    )


if __name__ == "__main__":
    main()