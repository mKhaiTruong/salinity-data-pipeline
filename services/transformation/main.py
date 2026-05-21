import sys
from fastapi import FastAPI

from core.exception import CustomException
from transformation.pipeline import TransformationPipeline

app = FastAPI()
pipeline = TransformationPipeline()

@app.get("/health")
def health():
    return {"status": "ok"}

@app.post("/run-transformation")
def run_transformation():
    try: 
        pipeline.main()
        return {"message": "Transformation started/completed successfully"}
    except Exception as e:
        raise CustomException(e, sys)