# FleetStream

FleetStream is a hands-on data engineering learning project built around NYC Taxi & Limousine Commission trip data.

The project simulates a small production-style fleet data platform with both streaming and batch data paths.

## Learning Objectives

The project is designed to build practical understanding of:

- Python
- SQL
- PostgreSQL
- Apache Kafka
- Docker
- event streaming
- batch processing
- Parquet
- AWS S3
- AWS Glue
- Apache Spark
- data lakes
- Bronze / Silver / Gold architecture
- data quality
- failure handling
- logging and observability
- basic Azure equivalents

## Project Scope

FleetStream uses NYC TLC trip records as simulated fleet operational events.

The project will include:

- a Kafka-based streaming path;
- PostgreSQL for validated operational data;
- dead-letter handling for invalid events;
- an S3-based batch data lake;
- Spark / Glue transformations;
- Bronze, Silver and Gold data layers;
- analytics SQL;
- structured logging and basic observability.

The initial project intentionally excludes:

- Kubernetes
- Airflow
- Terraform
- dbt
- machine learning
- LLMs
- FastAPI
- frontend development
- authentication
- microservices
- complex dashboards
- elaborate CI/CD

## Dataset

Source:

NYC Taxi & Limousine Commission Trip Record Data.

Initial dataset:

NYC TLC Yellow Taxi monthly Parquet data.

A small development sample will be extracted from the full source dataset for local development.

## Planned Architecture

```text
                NYC TLC DATA
               /            \
              /              \
         STREAMING           BATCH
             |                 |
           Kafka            S3 Bronze
             |                 |
          Consumer          Glue/Spark
             |                 |
         Validation          Silver
          /      \              |
       Valid    Invalid       Transform
         |         |             |
    PostgreSQL    DLQ           Gold
         |                       |
         +-----------+-----------+
                     |
                    SQL
                     |
              Business Insights