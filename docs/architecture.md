# FleetStream — System Architecture

## 1. Project Overview

FleetStream is a production-oriented data engineering learning
project that simulates fleet operations using publicly available
New York City Taxi and Limousine Commission (NYC TLC)
Yellow Taxi Trip Records.

The project demonstrates the design and implementation of
reproducible, reliable, and observable data pipelines using
batch and streaming processing techniques.

## 2. Project Objectives

- Develop reproducible data ingestion pipelines.
- Establish deterministic source-record identity.
- Implement data transformation and validation.
- Build event-driven streaming pipelines.
- Support idempotent data persistence.
- Develop batch processing and analytical data models.
- Implement automated testing and observability.
- Maintain traceable engineering decisions.

## 3. Technology Stack

### Implemented

| Technology | Responsibility |
|---|---|
| Python 3.11 | Pipeline implementation |
| pandas | Data exploration and transformation |
| PyArrow | Parquet processing |
| uv | Dependency and environment management |
| Hatchling | Python package build backend |
| pytest | Automated regression testing |
| Git and GitHub | Version control |

### Planned

| Technology | Responsibility |
|---|---|
| Apache Kafka | Event streaming |
| PostgreSQL | Operational data persistence |
| Docker Compose | Local infrastructure |
| Amazon S3 | Batch data storage |
| AWS Glue / Apache Spark | Batch data processing |
| SQL | Analytical querying |

## 4. High-Level System Architecture

The following represents the planned target architecture.

### 4.1 Streaming Pipeline

```mermaid
flowchart TD
    A[NYC TLC Source Data] --> B[Python Transformation]
    B --> C[Python Event Producer]
    C --> D[Apache Kafka]
    D --> E[Python Consumer]
    E --> F[Data Validation]
    F -->|Valid| G[PostgreSQL]
    F -->|Invalid| H[Dead Letter Queue]
    G --> I[SQL Analytics]
```

### 4.2 Batch Pipeline

```mermaid
flowchart TD
    A[NYC TLC Parquet Files] --> B[S3 Bronze Layer]
    B --> C[AWS Glue / Spark]
    C --> D[S3 Silver Layer]
    D --> E[Analytical Transformations]
    E --> F[S3 Gold Layer]
    F --> G[Analytical Queries]
```

## 5. Source Data

The initial dataset consists of NYC TLC Yellow Taxi Trip
Records for January 2026.

| Property | Value |
|---|---|
| Source format | Apache Parquet |
| Source records | 3,724,889 |
| Source columns | 20 |
| Development sample | 25,000 records |
| Sampling random seed | 42 |

The original dataset is excluded from Git version control.
A reproducible development sample is retained for development
and validation.

The source dataset does not provide a guaranteed unique
trip identifier or an actual vehicle identifier.

## 6. Data Transformation

The transformation module is located at:

`src/fleetstream/transform.py`

The implemented transformation workflow performs the following operations:

1. Read the source Parquet file.
2. Assign zero-based source-row numbers before reordering or filtering.
3. Calculate the SHA-256 digest of the source file.
4. Select all 20 original TLC attributes and the source-row number.
5. Normalize source column names using snake_case.
6. Insert the source-file hash as an explicit provenance attribute.
7. Generate a candidate logical trip identifier.
8. Generate a deterministic source-record identifier.

### 6.1 Normalized Trip Schema — Version 1

The transformed schema contains 24 columns: 20 original source
attributes, two provenance fields, and two generated identity fields.

| Position | Column | Logical data type | Category |
|---:|---|---|---|
| 1 | source_row_number | Integer | Provenance |
| 2 | source_file_hash | String | Provenance |
| 3 | vendor_id | Integer | Source |
| 4 | pickup_datetime | Timestamp | Source |
| 5 | dropoff_datetime | Timestamp | Source |
| 6 | passenger_count | Nullable integer | Source |
| 7 | trip_distance | Numeric | Source |
| 8 | rate_code_id | Nullable integer | Source |
| 9 | store_and_fwd_flag | Nullable string | Source |
| 10 | pickup_location_id | Integer | Source |
| 11 | dropoff_location_id | Integer | Source |
| 12 | payment_type | Integer | Source |
| 13 | fare_amount | Numeric | Source |
| 14 | extra | Numeric | Source |
| 15 | mta_tax | Numeric | Source |
| 16 | tip_amount | Numeric | Source |
| 17 | tolls_amount | Numeric | Source |
| 18 | improvement_surcharge | Numeric | Source |
| 19 | total_amount | Numeric | Source |
| 20 | congestion_surcharge | Nullable numeric | Source |
| 21 | airport_fee | Nullable numeric | Source |
| 22 | cbd_congestion_fee | Numeric | Source |
| 23 | trip_id | String | Identity |
| 24 | record_id | String | Identity |

The listed data types describe the intended logical schema.
Explicit runtime type enforcement and data validation are
not yet implemented.

### 6.2 Column Normalization

| Original TLC column | Normalized column |
|---|---|
| VendorID | vendor_id |
| tpep_pickup_datetime | pickup_datetime |
| tpep_dropoff_datetime | dropoff_datetime |
| RatecodeID | rate_code_id |
| PULocationID | pickup_location_id |
| DOLocationID | dropoff_location_id |
| Airport_fee | airport_fee |

All remaining source column names are preserved.

### 6.3 Transformation Guarantees

The transformation is designed to:

- Retain all 20 original TLC attributes.
- Preserve source observations and their original values.
- Preserve missing values without imputation.
- Preserve negative financial observations.
- Retain explicit source-file and source-row provenance.
- Maintain the existing identity-generation algorithms.
- Preserve source data types without additional coercion.

Data cleaning, type enforcement, and validation are separate
processing responsibilities.

### 6.4 Development Sample Verification

The expanded transformation was verified on December 12, 2026,
using the 25,000-record development sample.

| Metric | Observed result |
|---|---:|
| Input observations | 25,000 |
| Output observations | 25,000 |
| Output columns | 24 |
| Missing trip IDs | 0 |
| Duplicate trip IDs | 2 |
| Unique trip IDs | 24,998 |
| Missing record IDs | 0 |
| Duplicate record IDs | 0 |
| Unique record IDs | 25,000 |
| Record ID sorting invariance | Passed |
| Record ID filtering invariance | Passed |

The filtering operation used during diagnostic testing is not
a production data quality rule.

These results establish successful transformation of the
development sample, not validation of the entire source dataset.
## 7. Identity Architecture

FleetStream distinguishes between logical trip identity
and source-record identity.

### 7.1 Source File Identity

Each source artifact is identified using the SHA-256 digest
of its binary contents.

The filename is not included in the digest.

Consequently:

- Identical file contents produce identical file hashes.
- Renaming a file does not change its identity.
- Modifying file contents is expected to produce a different hash.

The source file hash identifies an exact binary artifact,
not necessarily a distinct logical dataset.

### 7.2 Logical Trip Identity

The `trip_id` is a candidate logical grouping identifier
derived from the following attributes:

- Pickup datetime
- Dropoff datetime
- Pickup location ID
- Dropoff location ID

Timestamps are serialized in ISO format with microsecond
precision. Location identifiers are converted to strings.

The values are joined using the `||` delimiter, encoded
using UTF-8, and hashed using SHA-256.

```text
trip_id = SHA256(
    pickup_datetime ||
    dropoff_datetime ||
    pickup_location_id ||
    dropoff_location_id
)
```

The trip identifier is not guaranteed to uniquely identify
a real-world trip. Distinct trips may share the same
observable identity attributes.

Duplicate trip IDs are therefore permitted.

### 7.3 Source-Record Identity

The `record_id` identifies an individual observation within
an exact source artifact.

It is derived from:

- Source file SHA-256 digest
- Original zero-based source-row number

```text
record_id = SHA256(
    source_file_hash ||
    source_row_number
)
```

The serialized payload uses the literal `||` delimiter
and UTF-8 encoding.

This design is intended to distinguish separate source
observations, including observations with identical trip
attributes.

The record ID is the planned primary key for operational
record persistence.

### 7.4 Source-Row Preservation and Provenance

Source-row numbers are assigned immediately after reading
the source file and are preserved during transformations.

Record IDs must not depend on the current DataFrame ordering
or index labels.

Sorting and filtering invariance have been verified through
automated tests and development sample diagnostics.

The transformed output retains both source_row_number and
source_file_hash as explicit provenance attributes.

Retaining these attributes supports:

- Source artifact identification.
- Record identity verification.
- Data lineage and traceability.
- Investigation of data quality incidents.
- Reconciliation between processing stages.

The source-file hash is calculated once per artifact and
broadcast across its transformed observations.

This introduces repeated metadata at the record level.
A source-file registry or storage-level optimization may
be considered during later development.

The row numbers of the development sample refer to positions
within the sample artifact, not positions within the original
full dataset.

### 7.5 Source File Versioning

A modified source artifact is expected to have a different
file hash and therefore different record IDs.

This supports source provenance and reproducibility.

The planned ingestion architecture will retain source version
metadata and distinguish historical artifacts from the
currently authoritative dataset version.

Version-aware querying and supersession rules must be
implemented to prevent analytical double counting.

## 8. Data Quality and Financial Adjustments

Initial data exploration identified several anomalies:

- Missing passenger counts and other source attributes.
- Zero and unusually large trip distances.
- Negative fares and total amounts.
- Invalid or unusually long trip durations.
- Duplicate candidate logical trip identifiers.

Investigation of the development sample identified two
pairs of records with matching logical trip attributes
and opposing financial amounts.

These observations are consistent with possible financial
reversals or adjustments, although their precise business
meaning has not been independently confirmed.

Such records must not be automatically removed solely
because their financial amounts are negative or their
trip identifiers are duplicated.

Data quality classification and rejection rules will be
implemented separately from identity generation.

### 8.1 Data Quality Dimensions

FleetStream considers six fundamental dimensions of data quality:

- Completeness
- Uniqueness
- Consistency
- Timeliness
- Validity
- Accuracy

Unusual observations are not automatically considered invalid.
Validation requirements must reflect the meaning of the data
and its intended analytical or operational use.

Validity does not necessarily guarantee accuracy.

### 8.2 Record Classification

FleetStream defines three data quality classifications.

| Classification | Condition | Planned action |
|---|---|---|
| Valid | No detected violations | Accept |
| Suspicious | Warnings without errors | Preserve and flag |
| Invalid | At least one error | Quarantine |

Classification precedence is:

Invalid > Suspicious > Valid

Validation must not silently modify or permanently discard
original source observations.

### 8.3 Initial Validation Rule Catalogue

| Rule ID | Condition | Severity |
|---|---|---|
| DQ-001 | Missing trip_id | Error |
| DQ-002 | Missing record_id | Error |
| DQ-003 | Missing pickup or dropoff timestamp | Error |
| DQ-004 | Dropoff precedes pickup | Error |
| DQ-005 | Negative trip distance | Error |
| DQ-006 | Missing passenger count | Warning |
| DQ-007 | Zero trip distance | Warning |
| DQ-008 | Trip distance exceeds 100 miles | Warning |
| DQ-009 | Trip duration exceeds 24 hours | Warning |
| DQ-010 | Negative fare amount | Warning |
| DQ-011 | Negative total amount | Warning |

The distance and duration thresholds are provisional
FleetStream anomaly-detection thresholds, not official
NYC TLC validation requirements.

Duplicate logical trip identifiers are permitted.

Duplicate source-record identifiers require separate
uniqueness and ingestion idempotency policies.

Payment code validation requires verification against
the official TLC data dictionary.

### 8.4 Validation Architecture

Validation will be implemented in a dedicated module:

`src/fleetstream/validation.py`

Automated validation tests will be located at:

`tests/test_validation.py`

The validation module will evaluate all applicable rules
and report every detected violation.

Rules whose prerequisites are missing or malformed must
be skipped safely rather than cause runtime exceptions.

Validation results will contain:

- Source-record identifier, when available.
- Source provenance for traceability.
- Overall record classification.
- A collection of detected rule violations.

Each violation will contain:

- A stable rule identifier.
- Severity.
- A descriptive message.

Structured results will support data quality reporting,
monitoring, quarantine workflows, and record investigation.

Pre-transformation safeguards are required to prevent
malformed identity inputs from causing transformation
failures before validation can occur.

Validation design was established on December 14, 2026.
Implementation remains pending.


### 8.5 Structured Validation Models

The validation module defines structured Python models for representing
individual data quality violations and overall record assessments.

#### ValidationSeverity

An enumeration representing the severity of an individual violation:

- ERROR: A violation that makes a record invalid.
- WARNING: A violation that makes a record suspicious but does not
  necessarily prevent further processing.

#### ValidationStatus

An enumeration representing the overall classification of a record:

- VALID
- SUSPICIOUS
- INVALID

Severity and status are represented by separate enumerations because
they describe different concepts at different levels of granularity.

#### ValidationViolation

A frozen dataclass containing:

- rule_id
- severity
- message

Each instance represents an individual data quality rule violation.

#### ValidationResult

A frozen dataclass containing:

- record_id
- source_file_hash
- source_row_number
- violations

Identifiers and provenance fields accommodate missing values so that
validation failures can still be represented when identifiers are absent.

Violations are stored in an immutable tuple.

The overall status is a computed property rather than an independently
assigned attribute:

- At least one ERROR results in INVALID.
- At least one WARNING without an ERROR results in SUSPICIOUS.
- No violations results in VALID.

Classification is independent of the ordering of violations.

#### Immutability and limitations

Frozen dataclasses and immutable tuples protect completed validation
results against accidental attribute reassignment and collection mutation
when constructed with the intended field types.

These mechanisms are not security guarantees and do not automatically
enforce type annotations at runtime.

The models represent validation outcomes but do not yet execute the
data quality rules.

#### Automated testing

Seven unit tests verify:

- Default empty violations and VALID classification.
- WARNING-only classification.
- ERROR-only classification.
- Error precedence and ordering invariance.
- Missing record identity and provenance preservation.
- ValidationViolation immutability.
- ValidationResult immutability.

All 30 project tests passed following implementation, including the
existing 23 transformation tests.

### 8.6 Record-Level Validation Engine

The validation module provides a record-level validation function:

validate_record(record: dict[str, object]) -> ValidationResult

The function accepts an individual normalized trip record and
returns a structured validation assessment.

The validation engine is independent of Kafka, PostgreSQL,
and cloud infrastructure, allowing its reuse in batch and
streaming pipelines and enabling isolated unit testing.

#### Validation execution

The validation function:

1. Extracts identifiers and source provenance.
2. Evaluates applicable data quality rules independently.
3. Accumulates detected violations in a mutable list.
4. Converts the completed violations collection into a tuple.
5. Constructs and returns a ValidationResult.

The overall validation status is derived automatically from
the collected violations.

The original source record is not modified during validation.

#### Missing-value detection

The internal _is_missing_identifier() helper provides
consistent detection of missing identifiers, including:

- None
- NaN
- pandas.NA
- Empty strings
- Whitespace-only strings
- Absent dictionary keys, retrieved as None

String values are evaluated after stripping whitespace.

Non-string scalar values are evaluated using pandas missing-value
detection. Scalar checks prevent ambiguous Boolean evaluations
when non-scalar values are encountered.

Missingness detection is separate from type and format validation.

#### Implemented rules

| Rule ID | Condition | Severity |
|---------|-----------|----------|
| DQ-001 | Missing trip identifier | ERROR |
| DQ-002 | Missing source record identifier | ERROR |

Both rules are evaluated independently so that simultaneous
violations are preserved.

#### Known limitations

- Only DQ-001 and DQ-002 are currently implemented.
- Non-missing malformed identifiers are not yet rejected.
- Identifier format validation is not yet implemented.
- Runtime schema enforcement remains pending.
- Blank string record identifiers are not consistently
  normalized to None in validation results.
- Source row number type handling requires refinement,
  including explicit treatment of Boolean values.
- Pre-transformation validation remains pending.
- Validation results currently reflect only implemented rules.
- Downstream routing and quarantine are not yet implemented.

#### Automated testing

Parameterized tests verify multiple representations of missing
identifiers using the same validation assertions.

Additional tests verify:

- Simultaneous missing identifier violations.
- Classification when both identifiers are present.
- Handling absent dictionary keys without raising KeyError.
- Source provenance preservation.
- Rule detection independent of violation ordering.

Thirteen additional test cases were introduced.

All 43 project test cases passed following implementation.


## 9. Testing Strategy

FleetStream uses pytest to verify individual functions and
protect against unintended transformation regressions.

Tests follow the Arrange, Act, Assert pattern and use
isolated, controlled inputs.

DataFrame transformation tests use a reusable, function-scoped
pytest fixture containing four synthetic source observations.

The fixture includes nonchronological timestamps, related
positive and negative financial observations, and nullable
source attributes.

### 9.1 Current Automated Test Coverage

| Test category | Passing tests |
|---|---:|
| File hashing | 6 |
| Logical trip identity | 3 |
| Source-record identity | 4 |
| DataFrame transformation | 10 |
| Total | 23 |

### 9.2 Verified Behaviors

- Deterministic file hashing.
- File-content sensitivity and filename independence.
- Empty file hashing and missing file exceptions.
- Known SHA-256 test vectors.
- Identifier determinism and hexadecimal format.
- Exact 24-column output schema and column ordering.
- Source observation count preservation.
- Record ID uniqueness and completeness.
- Record ID stability after sorting and filtering.
- Preservation of related financial observations.
- Source-file hash propagation.
- Source attribute, value, and data type preservation.
- Missing value preservation.
- Identity compatibility using fixed reference digests.

### 9.3 Latest Regression Results

Verified on December 12, 2026:

- Tests passed: 23
- Tests failed: 0
- Execution time: 0.22 seconds

Comprehensive identity-field sensitivity tests, malformed-input
validation, full-dataset verification, performance testing,
and infrastructure integration tests remain outstanding.

## 10. Python Package Architecture

FleetStream uses the Python src-layout convention.

```text
fleetstream/
├── data/
│   ├── raw/
│   └── sample/
├── docs/
│   └── architecture.md
├── sql/
├── src/
│   └── fleetstream/
│       ├── __init__.py
│       ├── explore.py
│       ├── create_sample.py
│       └── transform.py
├── tests/
│   └── test_transform.py
├── pyproject.toml
├── uv.lock
└── README.md
```

Hatchling provides the package build configuration.
The project is installed in editable mode through uv.

Reusable transformation functions are separated from
script execution using a main function and the Python
`__name__ == "__main__"` guard.

This enables safe module imports without automatically
executing the data transformation pipeline.

## 11. Engineering Decisions

| ID | Decision | Rationale |
|---|---|---|
| ED-001 | Use Parquet source data | Preserve structured, columnar source data |
| ED-002 | Use a reproducible development sample | Reduce development processing overhead |
| ED-003 | Use SHA-256 file-content hashing | Identify exact source artifacts |
| ED-004 | Separate trip and record identifiers | Preserve logical grouping and source identity |
| ED-005 | Preserve source-row numbers | Maintain identity during reordering and filtering |
| ED-006 | Retain potential financial adjustments | Avoid premature deletion of meaningful records |
| ED-007 | Use Python src-layout packaging | Support reusable and importable components |
| ED-008 | Use pytest regression tests | Detect unintended behavioral changes |
| ED-009 | Preserve source artifact provenance | Support reproducibility and version tracking |
| ED-010 | Retain all 20 source attributes | Prevent premature information loss |
| ED-011 | Define a normalized 24-column schema | Establish a consistent downstream data contract |
| ED-012 | Store source-file hashes at record level | Support explicit provenance and identity verification |
| ED-013 | Separate normalization from data validation | Preserve source values and defer cleaning decisions |
| ED-014 | Separate validation from transformation | Maintain separation of concerns |
| ED-015 | Use three-tier quality classification | Distinguish invalid and suspicious observations |
| ED-016 | Evaluate all applicable validation rules | Support comprehensive quality diagnostics |
| ED-017 | Return structured validation results | Enable traceability, monitoring, and analysis |
| ED-018 | Preserve source values during validation | Prevent unauthorized or premature data modification |

### ED-019 — Structured validation results

Decision:
Represent validation violations and record assessments using separate
frozen Python dataclasses and severity/status enumerations.

Rationale:
This provides explicit structure, separates individual violations from
record-level classification, and avoids unnecessary external dependencies.

The overall status is derived from recorded violations to prevent
inconsistent manually assigned classifications.

Trade-offs:
Dataclasses do not automatically enforce runtime types or provide
serialization and schema validation capabilities comparable to dedicated
validation frameworks.

Runtime input validation and serialization will be handled explicitly
when integrating the validation layer with downstream pipeline components.

### ED-020 — Infrastructure-independent record validation

Decision:
Implement record-level validation as a standalone function
that accepts a normalized dictionary and returns a structured
ValidationResult.

Rationale:
A dictionary-based input contract allows straightforward
integration with both batch records and deserialized streaming
events.

Separating validation from infrastructure enables isolated
testing and avoids coupling business rules to Kafka,
PostgreSQL, or cloud services.

Violations are accumulated in a mutable list during execution
and converted into an immutable tuple when constructing the
completed validation result.

Trade-offs:
Dictionaries do not automatically enforce runtime field types
or schema requirements.

Explicit missing-value, type, format, and business-rule checks
are therefore required.

Record-by-record validation is appropriate for FleetStream's
initial learning scope. Larger batch workloads may benefit
from vectorized or distributed validation approaches.

## 12. Current Implementation Status

Baseline: December 12, 2026 — Week 2.

- [x] Local development environment
- [x] Source data exploration
- [x] Reproducible development sample
- [x] Python package configuration
- [x] Initial transformation module
- [x] Deterministic file hashing
- [x] Candidate logical trip identity
- [x] Deterministic source-record identity
- [x] Manual sorting and filtering invariance checks
- [x] Initial identity unit tests
- [x] Reusable synthetic DataFrame fixture
- [x] Automated DataFrame transformation tests
- [x] Normalized 24-column transformation schema
- [x] Explicit source-file provenance
- [x] Source attribute and missing value preservation tests
- [x] Known-answer identity compatibility tests
- [x] Expanded development sample verification
- [x] Data quality classification design
- [x] Initial validation rule catalogue and architecture
- [ ] Data quality validation
- [ ] Runtime schema and data type enforcement
- [ ] Synthetic vehicle assignment
- [ ] Full-dataset transformation validation
- [ ] Kafka streaming infrastructure
- [ ] PostgreSQL persistence
- [ ] AWS batch processing pipeline
- [ ] Monitoring and observability
- [ ] Integration testing

## 13. Known Limitations

- Logical trip identifiers are not guaranteed to be unique.
- Source-record identifiers are artifact-specific.
- Source-file version management is not yet implemented.
- Source-file hashes are repeated across observations.
- Runtime schema and data type enforcement remain outstanding.
- Formal data quality classification is not yet implemented.
- Runtime validation of malformed identity inputs remains
  outstanding.
- Full-dataset transformation correctness and performance
  have not yet been established.
- Streaming event serialization and schema version management
  are not yet implemented.
- Operational infrastructure integration testing remains
  outstanding.

This document will be updated as the implementation evolves.