import os
os.environ["PREFECT_API_URL"] = "http://127.0.0.1:4200/api"

import httpx
from prefect import flow, task

BASE = {
    "ingestion":      "http://localhost:7861",
    "transformation": "http://localhost:7862",
    "data_drift":     "http://localhost:7863",
}

@task
def run_ingestion():
    r = httpx.post(f"{BASE['ingestion']}/run-ingestion", timeout=300)
    r.raise_for_status()

@task
def run_transformation():
    r = httpx.post(f"{BASE['transformation']}/run-transformation", timeout=300)
    r.raise_for_status()

@task
def run_data_drift():
    r = httpx.post(f"{BASE['data_drift']}/run-data-drift", timeout=300)
    r.raise_for_status()

@flow(name="salinity-data-pipeline")
def data_pipeline():
    run_ingestion()
    run_transformation()
    run_data_drift()

if __name__ == "__main__":
    data_pipeline()