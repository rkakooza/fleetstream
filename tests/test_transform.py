import pytest
import pandas as pd
from fleetstream.transform import (
    calculate_file_hash,
    generate_trip_id,
    generate_record_id,
    transform_trips,
)

def test_file_hash_deterministic(tmp_path):
    # Arrange
    source_file_path = tmp_path / "sample.txt"
    source_file_path.write_bytes(b"FleetStream test data")

    # Act
    first_hash = calculate_file_hash(str(source_file_path))
    second_hash = calculate_file_hash(str(source_file_path))

    # Assert
    assert first_hash == second_hash

def test_file_hash_content_change(tmp_path):
    # Arrange
    source_file_path = tmp_path / "sample.txt"
    source_file_path.write_bytes(b"FleetStream test data A")

    # Act
    first_hash = calculate_file_hash(str(source_file_path))
    source_file_path.write_bytes(b"FleetStream test data B")
    second_hash = calculate_file_hash(str(source_file_path))

    # Assert
    assert first_hash != second_hash


def test_file_hash_filename_independence(tmp_path):
    # Arrange
    source_file_path_a = tmp_path / "sampleA.txt"
    source_file_path_b = tmp_path / "sampleB.txt"

    file_content = b"FleetStream test data"
    source_file_path_a.write_bytes(file_content)
    source_file_path_b.write_bytes(file_content)



    # Act
    first_hash = calculate_file_hash(str(source_file_path_a))
    second_hash = calculate_file_hash(str(source_file_path_b))

    # Assert
    assert first_hash == second_hash


def test_file_hash_empty_file(tmp_path):
    # Arrange
    source_file_path = tmp_path / "empty.txt"
    source_file_path.write_bytes(b"")

    expected_hash = (
        'e3b0c44298fc1c149afbf4c8996fb924'
        '27ae41e4649b934ca495991b7852b855'
    )


    # Act
    actual_hash = calculate_file_hash(str(source_file_path))

    # Assert
    assert actual_hash == expected_hash

def test_file_hash_nonexistent_file(tmp_path):
    # Arrange
    source_file_path = tmp_path / "missing.txt"

    # Act and Assert
    with pytest.raises(FileNotFoundError):
        calculate_file_hash(str(source_file_path))

def test_file_hash_known_digest(tmp_path):
    # Arrange
    source_file_path = tmp_path / "known.txt"
    source_file_path.write_bytes(b"abc")

    expected_hash = (
            'ba7816bf8f01cfea414140de5dae2223'
            'b00361a396177a9cb410ff61f20015ad'
    )

    # Act
    actual_hash = calculate_file_hash(source_file_path)

    # Assert
    assert actual_hash == expected_hash



def test_trip_id_deterministic():
    # Arrange
    pickup_datetime = pd.Timestamp("2026-01-10 10:00:00")
    dropoff_datetime = pd.Timestamp("2026-01-10 10:25:00")
    pickup_location_id = 132
    dropoff_location_id = 236

    # Act
    first_trip_id = generate_trip_id(
        pickup_datetime,
        dropoff_datetime,
        pickup_location_id,
        dropoff_location_id,
    )

    second_trip_id = generate_trip_id(
        pickup_datetime,
        dropoff_datetime,
        pickup_location_id,
        dropoff_location_id,
    )

    # Assert
    assert first_trip_id == second_trip_id

def test_trip_id_different_inputs():
    # Arrange
    pickup_datetime = pd.Timestamp("2026-01-10 10:00:00")
    dropoff_datetime = pd.Timestamp("2026-01-10 10:25:00")
    pickup_location_id = 132
    original_dropoff_location_id = 236
    changed_dropoff_location_id = 237

    # Act
    first_trip_id = generate_trip_id(
        pickup_datetime,
        dropoff_datetime,
        pickup_location_id,
        original_dropoff_location_id,
    )

    second_trip_id = generate_trip_id(
        pickup_datetime,
        dropoff_datetime,
        pickup_location_id,
        changed_dropoff_location_id,
    )

    # Assert
    assert first_trip_id != second_trip_id

def test_trip_id_format():
    # Arrange
    pickup_datetime = pd.Timestamp("2026-01-10 10:00:00")
    dropoff_datetime = pd.Timestamp("2026-01-10 10:25:00")
    pickup_location_id = 132
    dropoff_location_id = 236
    expected_hex_length = 64
    valid_hex_chars = set("0123456789abcdef")

    # Act
    trip_id = generate_trip_id(
        pickup_datetime,
        dropoff_datetime,
        pickup_location_id,
        dropoff_location_id,
    )

    # Assert
    assert isinstance(trip_id, str)
    assert len(trip_id) == expected_hex_length
    assert all(char in valid_hex_chars for char in trip_id)

def test_record_id_deterministic():
    # Arrange
    source_file_hash = "a" * 64
    source_row_number = 100

    # Act
    first_record_id = generate_record_id(source_file_hash, source_row_number)
    second_record_id = generate_record_id(source_file_hash, source_row_number)

    # Assert
    assert first_record_id == second_record_id

def test_record_id_different_rows():
    # Arrange
    source_file_hash = "a" * 64
    original_source_row_number = 100
    changed_source_row_number = 101

    # Act
    first_record_id = generate_record_id(
        source_file_hash,
        original_source_row_number,
    )

    second_record_id = generate_record_id(
        source_file_hash,
        changed_source_row_number,
    )

    # Assert
    assert first_record_id != second_record_id


def test_record_id_different_files():
    # Arrange
    original_source_file_hash = "a" * 64
    changed_source_file_hash = "b" * 64
    source_row_number = 100

    # Act
    first_record_id = generate_record_id(
        original_source_file_hash,
        source_row_number,
    )

    second_record_id = generate_record_id(
        changed_source_file_hash,
        source_row_number,
    )

    # Assert
    assert first_record_id != second_record_id

def test_record_id_format():
    # Arrange
    source_file_hash = "a" * 64
    source_row_number = 100
    expected_hex_length = 64
    valid_hex_chars = set("0123456789abcdef")

    # Act
    record_id = generate_record_id(
        source_file_hash,
        source_row_number,
    )

    # Assert
    assert isinstance(record_id, str)
    assert len(record_id) == expected_hex_length
    assert all(char in valid_hex_chars for char in record_id)

@pytest.fixture
def sample_source_df() -> pd.DataFrame:
    """Provide synthetic source trip records for transformation tests."""
    source_data = {
        "source_row_number": [0, 1, 2, 3],
        "tpep_pickup_datetime": pd.to_datetime([
            "2026-01-10 10:00:00",
            "2026-01-10 09:00:00",
            "2026-01-10 10:00:00",
            "2026-01-10 11:00:00",
        ]),
        "tpep_dropoff_datetime": pd.to_datetime([
            "2026-01-10 10:25:00",
            "2026-01-10 09:15:00",
            "2026-01-10 10:25:00",
            "2026-01-10 11:30:00",
        ]),
        "PULocationID": [132, 161, 132, 48],
        "DOLocationID": [236, 170, 236, 79],
        "trip_distance": [5.2, 2.1, 5.2, 7.5],
        "passenger_count": pd.Series([2, 1, 2, pd.NA], dtype="Int64"),
        "fare_amount": [20.0, 12.0, -20.0, 25.0],
        "total_amount": [25.0, 15.0, -25.0, 30.0],
        "payment_type": [4, 1, 4, 2],
        "store_and_fwd_flag": ["N", "Y", "N", None],
        "VendorID": [2, 1, 2, 2],
        "RatecodeID": pd.Series([1, 1, 1, pd.NA], dtype="Int64"),
        "extra": [1.0, 0.5, -1.0, 1.0],
        "mta_tax": [0.5, 0.5, -0.5, 0.5],
        "tip_amount": [1.0, 0.0, -1.0, 2.5],
        "tolls_amount": [0.5, 0.0, -0.5, 0.0],
        "improvement_surcharge": [1.0, 1.0, -1.0, 1.0],
        "congestion_surcharge": [0.5, 0.0, -0.5, None],
        "Airport_fee": [0.0, 1.0, 0.0, None],
        "cbd_congestion_fee": [0.5, 0.0, -0.5, 0.0],
    }

    sample_df = pd.DataFrame(source_data)

    return sample_df

def test_transform_trips_schema(sample_source_df):
    # Arrange
    source_file_hash = "a" * 64
    expected_columns = [
        "source_row_number",
        "source_file_hash",
        "vendor_id",
        "pickup_datetime",
        "dropoff_datetime",
        "passenger_count",
        "trip_distance",
        "rate_code_id",
        "store_and_fwd_flag",
        "pickup_location_id",
        "dropoff_location_id",
        "payment_type",
        "fare_amount",
        "extra",
        "mta_tax",
        "tip_amount",
        "tolls_amount",
        "improvement_surcharge",
        "total_amount",
        "congestion_surcharge",
        "airport_fee",
        "cbd_congestion_fee",
        "trip_id",
        "record_id",
    ]

    # Act
    transformed_df = transform_trips(
        sample_source_df,
        source_file_hash,
    )

    # Assert
    assert transformed_df.columns.to_list() == expected_columns

def test_transform_trips_row_count(sample_source_df):
    # Arrange
    source_file_hash = "a" * 64
    expected_row_count = len(sample_source_df)

    # Act
    transformed_df = transform_trips(
        sample_source_df,
        source_file_hash,
    )
    actual_row_count = len(transformed_df)

    # Assert
    assert actual_row_count == expected_row_count

def test_transform_trips_record_id_unique(sample_source_df):
    # Arrange
    source_file_hash = "a" * 64
    expected_record_count = len(sample_source_df)

    # Act
    transformed_df = transform_trips(
        sample_source_df,
        source_file_hash,
    )

    record_ids = transformed_df["record_id"]

    # Assert
    assert not record_ids.isna().any()
    assert record_ids.is_unique
    assert record_ids.nunique() == expected_record_count

def test_transform_trips_record_id_sorting_invariance(sample_source_df):
    # Arrange
    source_file_hash = "a" * 64
    baseline_df = transform_trips(
        sample_source_df,
        source_file_hash,
    )

    # Act
    sorted_df = sample_source_df.sort_values(
        by=['tpep_pickup_datetime'],
        kind="stable",
    )
    sorted_df = sorted_df.reset_index(drop=True)


    transformed_df = transform_trips(
        sorted_df,
        source_file_hash,
    )

    # Assert
    baseline_record_ids = (
        baseline_df
        .set_index("source_row_number")["record_id"]
        .sort_index()
    )
    transformed_record_ids = (
        transformed_df
        .set_index("source_row_number")["record_id"]
        .sort_index()
    )
    pd.testing.assert_series_equal(baseline_record_ids, transformed_record_ids)

def test_transform_trips_record_id_filtering_invariance(sample_source_df):
    # Arrange
    source_file_hash = "a" * 64
    original_row_count = len(sample_source_df)

    baseline_df = transform_trips(
        sample_source_df,
        source_file_hash,
    )

    # Act
    filtered_df = (
        sample_source_df
        .query("fare_amount > 0")
        .reset_index(drop=True)
    )

    expected_source_rows = filtered_df["source_row_number"].to_list()

    transformed_df = transform_trips(
        filtered_df,
        source_file_hash,
    )

    # Assert
    assert len(expected_source_rows) < original_row_count

    baseline_record_ids = (
        baseline_df
        .set_index("source_row_number")["record_id"]
    )

    expected_record_ids = (
        baseline_record_ids
        .loc[expected_source_rows]
        .sort_index()
    )

    transformed_record_ids = (
        transformed_df
        .set_index("source_row_number")["record_id"]
        .sort_index()
    )

    pd.testing.assert_series_equal(
        expected_record_ids,
        transformed_record_ids,
    )

def test_transform_trips_financial_record_preservation(sample_source_df):
    # Arrange
    source_file_hash = "a" * 64
    related_source_rows = [0, 2]



    # Act
    transformed_df = transform_trips(
        sample_source_df,
        source_file_hash,
    )
    related_records = (
        transformed_df
        .set_index("source_row_number")
        .loc[related_source_rows]
    )

    # Assert
    assert len(related_source_rows) == len(related_records)
    assert related_records["trip_id"].nunique() == 1
    assert related_records["record_id"].nunique() == 2
    assert related_records["fare_amount"].to_list() == [20.0, -20.0]
    assert related_records["total_amount"].to_list() == [25.0, -25.0]
    assert related_records["total_amount"].sum() == 0.0

def test_transform_trips_source_file_hash(sample_source_df):
    # Arrange
    source_file_hash = "a" * 64
    expected_hashes = [source_file_hash] * len(sample_source_df)

    # Act
    transformed_df = transform_trips(
        sample_source_df,
        source_file_hash,
    )

    # Assert
    assert transformed_df["source_file_hash"].to_list() == expected_hashes

def test_transform_trips_source_attribute_preservation(sample_source_df):
    # Arrange
    source_file_hash = "a" * 64

    expected_df = sample_source_df.rename(
        columns={
            "VendorID": "vendor_id",
            "tpep_pickup_datetime": "pickup_datetime",
            "tpep_dropoff_datetime": "dropoff_datetime",
            "RatecodeID": "rate_code_id",
            "PULocationID": "pickup_location_id",
            "DOLocationID": "dropoff_location_id",
            "Airport_fee": "airport_fee",
        }
    ).copy()

    # Act
    transformed_df = transform_trips(
        sample_source_df,
        source_file_hash,
    )

    actual_df = transformed_df[expected_df.columns]

    # Assert
    pd.testing.assert_frame_equal(
        expected_df,
        actual_df,
    )

def test_transform_trips_missing_value_preservation(sample_source_df):
    # Arrange
    source_file_hash = "a" * 64

    nullable_columns = [
        "passenger_count",
        "rate_code_id",
        "store_and_fwd_flag",
        "congestion_surcharge",
        "airport_fee",
    ]

    # Act
    transformed_df = transform_trips(
        sample_source_df,
        source_file_hash,
    )

    missing_values = (
        transformed_df
        .set_index("source_row_number")
        .loc[3, nullable_columns]
    )

    # Assert
    assert isinstance(missing_values, pd.Series)
    assert missing_values.isna().all()

def test_transform_trips_identity_compatibility(sample_source_df):
    # Arrange
    source_file_hash = "a" * 64

    expected_trip_ids = [
        "ab9b5f056404f9c7473bfc5b00b5cd6e5716563718efef66926ac345721140fe",
        "cfcc121e6334d4b397b82b0b2762664ce1b3fd124ec74ed4580e372d2791ccd9",
        "ab9b5f056404f9c7473bfc5b00b5cd6e5716563718efef66926ac345721140fe",
        "0ba9d9efdbd172a3e4e9a7c1c65271b3cfdf25c63023b0ba415193bf8ded2e89",
    ]

    expected_record_ids = [
        "83c589612cd932daa72592ea43380533a7a2ed38871c79bce586441e18b514a4",
        "d2c21e3a766dc0f06563101a58d5d8627dee857bc27cc1a7b878500d517eaf7f",
        "501388e2ab5b4ab6b940e7fc0b4c9510de0aa8fac8c5660929efd9ad7d744e8f",
        "72385b6b9c92c94b2ca48f4ecc1cba6c5d6e2722a28141a630bdf97a013cd615",
    ]

    # Act
    transformed_df = transform_trips(
        sample_source_df,
        source_file_hash,
    )

    # Assert
    assert transformed_df["trip_id"].to_list() == expected_trip_ids
    assert transformed_df["record_id"].to_list() == expected_record_ids