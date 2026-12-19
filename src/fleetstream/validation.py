from dataclasses import dataclass
from enum import Enum

import pandas as pd


class ValidationSeverity(Enum):
    """Severity levels for individual validation violations."""

    ERROR = "ERROR"
    WARNING = "WARNING"


class ValidationStatus(Enum):
    """Overall data quality classifications for records."""

    VALID = "VALID"
    SUSPICIOUS = "SUSPICIOUS"
    INVALID = "INVALID"


@dataclass(frozen=True)
class ValidationViolation:
    """Represents an individual data quality rule violation."""

    rule_id: str
    severity: ValidationSeverity
    message: str

@dataclass(frozen=True)
class ValidationResult:
    """Represents the validation assessment of a source record."""

    record_id: str | None
    source_file_hash: str | None
    source_row_number: int | None
    violations: tuple[ValidationViolation, ...] = ()

    @property
    def status(self) -> ValidationStatus:
        """Determine the overall status from recorded violations."""

        has_error = any(
            violation.severity == ValidationSeverity.ERROR
            for violation in self.violations
        )

        if has_error:
            return ValidationStatus.INVALID

        has_warning = any(
            violation.severity == ValidationSeverity.WARNING
            for violation in self.violations
        )

        if has_warning:
            return ValidationStatus.SUSPICIOUS

        return ValidationStatus.VALID

def _is_missing_identifier(value: object) -> bool:
    """Determine whether an identifier is missing."""

    # If the value is a string:
    #   Check whether it is empty after stripping whitespace.
    if isinstance(value, str):
        return not value.strip()


    # If the value is a scalar:
    #    Check whether pandas considers it missing.
    if pd.api.types.is_scalar(value):
        return bool(pd.isna(value)) # type: ignore

    # 3. Otherwise, return False.
    return False

def validate_record(record: dict[str, object]) -> ValidationResult:
    """Evaluate data quality rules for a normalized trip record."""

    violations: list[ValidationViolation] = []

    # Extract identifiers and source provenance.
    trip_id = record.get("trip_id")
    record_id = record.get("record_id")
    source_file_hash = record.get("source_file_hash")
    source_row_number = record.get("source_row_number")

    # DQ-001: Check for a missing trip ID.
    if _is_missing_identifier(trip_id):
        violation = ValidationViolation(
            rule_id="DQ-001",
            severity=ValidationSeverity.ERROR,
            message="Trip ID is missing",
        )
        violations.append(violation)

    # DQ-002: Check for a missing record ID.
    if _is_missing_identifier(record_id):
        violation = ValidationViolation(
            rule_id="DQ-002",
            severity=ValidationSeverity.ERROR,
            message="Record ID is missing",
        )
        violations.append(violation)

    # Construct and return a ValidationResult.
    return ValidationResult(
        record_id=(
            record_id if isinstance(record_id, str) else None
        ),
        source_file_hash=(
            source_file_hash if isinstance(source_file_hash, str) else None
        ),
        source_row_number=(
            source_row_number if isinstance(source_row_number, int) else None
        ),
        violations=tuple(violations)
    )

