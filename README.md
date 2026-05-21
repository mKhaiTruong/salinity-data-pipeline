# salinity-data-pipeline

> Repo 1/3 — Data ingestion, transformation, and drift detection 
> for the Mekong Delta salinity forecasting system.

## Overview

Automated data pipeline that:
1. Ingests raw salinity data from Kaggle (Mekong Delta sensor stations)
2. Transforms wide-format CSV → standardized time series schema
3. Detects distribution drift per station (KS test)
4. Pushes clean data to Kaggle Dataset for model training (Repo 2)
5. Uploads drift baseline to AWS S3

## Part of a 3-repo system

| Repo | Role |
|------|------|
| **salinity-data-pipeline** (this) | Data pipeline |
| salinity-ml | Training, evaluation, ONNX export |
| salinity-platform | Serving, observability, Claude Architecture |

## Stack

![Python](https://img.shields.io/badge/Python-3.12-blue)
![FastAPI](https://img.shields.io/badge/FastAPI-serving-green)
![Prefect](https://img.shields.io/badge/Prefect-3-darkblue)
![Docker](https://img.shields.io/badge/Docker-containerized-blue)
![AWS S3](https://img.shields.io/badge/AWS-S3-orange?logo=amazonaws)
![Kaggle](https://img.shields.io/badge/Kaggle-dataset-blue?logo=kaggle)

## Architecture
Kaggle Dataset (raw)
↓
ingestion service    → download raw CSV
↓
transformation service → wide→long format, train/valid/infer split
↓                → push to Kaggle Dataset (clean)
data_drift service   → KS test per station
→ upload baseline to S3

## Quickstart

### Option 1 — Pull from DockerHub
```bash
make setup   # first time: create artifacts/, copy .env.example
# fill in .env with your credentials
make up
make run
```

### Option 2 — Build locally
```bash
make setup
# fill in .env
make build
make up
make run

After pulling images from dockerhub, you only need to use the command 'make up'
```

## Data Sources

- **Input:** [Saline Intrusion in the Mekong Delta 2021-2022](https://www.kaggle.com/datasets/patricklford/saline-intrusion-in-the-mekong-delta-2021-2022)
- **Output:** Kaggle Dataset `khaitruong/clean-salinity`
- **Baseline:** `s3://salinity-data-pipeline/salinity_baseline.json`

## Known Limitations

- GEE (Google Earth Engine) integration planned but blocked pending GCP quota approval
- Dataset small (408 rows, 30 stations) — placeholder until sensor data from research partner available
- WSL users: run `make up` only after `make setup` (Docker bind mount quirk)