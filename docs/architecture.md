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

The current transformation module is located at:

`src/fleetstream/transform.py`

The implemented transformation performs the following operations:

1. Read the source Parquet file.
2. Assign zero-based source-row numbers before reordering
   or filtering records.
3. Calculate the SHA-256 digest of the source file.
4. Select and normalize the initial trip attributes.
5. Generate a candidate logical trip identifier.
6. Generate a deterministic source-record identifier.

The current transformed schema contains 13 columns.

The complete event schema and data validation rules will
be finalized in subsequent development milestones.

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

### 7.4 Source-Row Preservation

Source-row numbers are assigned immediately after reading
the source file and are preserved during transformations.

Record IDs must not depend on the current DataFrame ordering.

Sorting and filtering invariance have been manually verified
using the development sample.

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

## 9. Testing Strategy

FleetStream uses pytest to verify the behavior of individual
functions and protect against unintended regressions.

Tests follow the Arrange, Act, Assert pattern and use
isolated, controlled inputs.

### Current Automated Test Coverage

| Test category | Passing tests |
|---|---:|
| File hashing | 6 |
| Logical trip identity | 3 |
| Source-record identity | 4 |
| Total | 13 |

The current unit tests cover:

- Deterministic hashing.
- File-content changes.
- Filename independence.
- Empty file hashing.
- Missing file exceptions.
- Known SHA-256 test vectors.
- Identifier determinism.
- Selected identity input changes.
- Identifier length and hexadecimal format.

Automated DataFrame transformation tests, comprehensive
identity-field sensitivity tests, exact identifier
serialization tests, malformed-input tests, and integration
tests remain planned.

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

## 12. Current Implementation Status

Baseline: December 5, 2026 — Week 1.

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
- [ ] Complete transformed event schema
- [ ] Automated DataFrame transformation tests
- [ ] Data quality validation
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
- Source provenance storage has not been finalized.
- The transformation currently retains only a subset of
  the original source attributes.
- Full-dataset transformation correctness and performance
  have not yet been established.
- Runtime validation of malformed identity inputs remains
  outstanding.

This document will be updated as the implementation evolves.