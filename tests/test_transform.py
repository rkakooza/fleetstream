import pytest
import pandas as pd
from fleetstream.transform import (
    calculate_file_hash, generate_trip_id, generate_record_id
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