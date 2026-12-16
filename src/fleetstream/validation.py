from enum import Enum
from dataclasses import dataclass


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

