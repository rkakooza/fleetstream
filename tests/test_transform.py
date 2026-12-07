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
        "passenger_count": [2, 1, 2, 3],
        "fare_amount": [20.0, 12.0, -20.0, 25.0],
        "total_amount": [25.0, 15.0, -25.0, 30.0],
        "payment_type": [4, 1, 4, 2],
        "store_and_fwd_flag": ["N", "N", "N", "Y"],
    }

    sample_df = pd.DataFrame(source_data)

    return sample_df

def test_transform_trips_schema(sample_source_df):
    # Arrange
    source_file_hash = "a" * 64
    expected_columns = [
        "source_row_number",
        "pickup_datetime",
        "dropoff_datetime",
        "pickup_location_id",
        "dropoff_location_id",
        "trip_distance",
        "passenger_count",
        "fare_amount",
        "total_amount",
        "payment_type",
        "store_and_fwd_flag",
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