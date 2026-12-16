import pytest
from dataclasses import FrozenInstanceError

from fleetstream.validation import (
	ValidationStatus,
	ValidationSeverity,
	ValidationViolation,
	ValidationResult,
)

def test_validation_result_no_violations():
    # Arrange
    record_id = "a" * 64
    source_file_hash = "b" * 64
    source_row_number = 100

    # Act
    result = ValidationResult(
        record_id=record_id,
        source_file_hash=source_file_hash,
        source_row_number=source_row_number,
    )

    # Assert
    assert result.violations == ()
    assert result.status == ValidationStatus.VALID

def	test_validation_result_warning_only():
    # Arrange
    record_id = "a" * 64
    source_file_hash = "b" * 64
    source_row_number = 100
    warning = ValidationViolation(
        rule_id="DQ-006",
        severity = ValidationSeverity.WARNING,
        message = "Passenger count is missing",

    )

    # Act
    result = ValidationResult(
        record_id=record_id,
        source_file_hash=source_file_hash,
        source_row_number=source_row_number,
        violations=(warning,),

    )
    # Assert
    assert result.violations == (warning,)
    assert result.status == ValidationStatus.SUSPICIOUS

def	test_validation_result_error_only():
    # Arrange
    record_id = "a" * 64
    source_file_hash = "b" * 64
    source_row_number = 100
    error = ValidationViolation(
        rule_id="DQ-005",
        severity = ValidationSeverity.ERROR,
        message = "Trip distance is negative",

    )

    # Act
    result = ValidationResult(
        record_id=record_id,
        source_file_hash=source_file_hash,
        source_row_number=source_row_number,
        violations=(error,),

    )
    # Assert
    assert result.violations == (error,)
    assert result.status == ValidationStatus.INVALID

def	test_validation_result_error_precedence():
    # Arrange
    record_id = "a" * 64
    source_file_hash = "b" * 64
    source_row_number = 100

    warning = ValidationViolation(
            rule_id="DQ-006",
            severity = ValidationSeverity.WARNING,
            message = "Passenger count is missing",
    )

    error = ValidationViolation(
        rule_id="DQ-005",
        severity = ValidationSeverity.ERROR,
        message = "Trip distance is negative",

    )

    # Act
    warning_first_result = ValidationResult(
        record_id=record_id,
        source_file_hash=source_file_hash,
        source_row_number=source_row_number,
        violations=(warning, error),
    )

    error_first_result = ValidationResult(
    record_id=record_id,
    source_file_hash=source_file_hash,
    source_row_number=source_row_number,
    violations=(error, warning),
    )

    # Assert
    assert warning_first_result.violations == (warning, error)
    assert warning_first_result.status == ValidationStatus.INVALID
    assert error_first_result.violations == (error, warning)
    assert error_first_result.status == ValidationStatus.INVALID

def	test_validation_result_missing_record_id():
    # Arrange
    record_id = None
    source_file_hash = "b" * 64
    source_row_number = 100
    error = ValidationViolation(
        rule_id="DQ-002",
        severity = ValidationSeverity.ERROR,
        message = "Record ID is missing",

    )

    # Act
    result = ValidationResult(
        record_id=record_id,
        source_file_hash=source_file_hash,
        source_row_number=source_row_number,
        violations=(error,),

    )
    # Assert
    assert result.record_id is None
    assert result.source_file_hash == source_file_hash
    assert result.source_row_number == source_row_number
    assert result.violations == (error,)
    assert result.status == ValidationStatus.INVALID

def test_validation_violation_immutability():
    # Arrange
    warning = ValidationViolation(
        rule_id="DQ-006",
        severity=ValidationSeverity.WARNING,
        message="Passenger count is missing",
    )

    # Act and Assert
    with pytest.raises(FrozenInstanceError):
        warning.severity = ValidationSeverity.ERROR  # pyright: ignore[reportAttributeAccessIssue]

    assert warning.severity == ValidationSeverity.WARNING

def	test_validation_result_immutability():
    # Arrange
    record_id = "a" * 64
    source_file_hash = "b" * 64
    source_row_number = 100
    warning = ValidationViolation(
        rule_id="DQ-006",
        severity=ValidationSeverity.WARNING,
        message="Passenger count is missing",
    )

    # Act
    result = ValidationResult(
        record_id=record_id,
        source_file_hash=source_file_hash,
        source_row_number=source_row_number,
        violations=(warning,),

    )

    # Act and Assert

    # with pytest.raises(FrozenInstanceError):
    #     result.violations = ()  # pyright: ignore[reportAttributeAccessIssue]

    with pytest.raises(FrozenInstanceError):
        setattr(result, "violations", ())

    assert result.violations == (warning,)
    assert result.status == ValidationStatus.SUSPICIOUS