import sys

from core.logging import logger
from core.exception import CustomException
from ingestion.config import ConfigurationManager
from ingestion.components import Ingestion

class IngestionPipeline:
    def __init__(self):
        pass
        
    def main(self):
        cfg_manager     = ConfigurationManager()
        ingestion_cfgs  = cfg_manager.get_ingestion_configs()
        for cfg in ingestion_cfgs:
            Ingestion(config=cfg).fetch_data()


if __name__ == "__main__":
    STAGE_NAME = "Data Ingestion Stage"
    try:
        logger.info(f">>>>>> stage {STAGE_NAME} started <<<<<<")
        data_ingestion = IngestionPipeline()
        data_ingestion.main()
        logger.info(f">>>>>> stage {STAGE_NAME} completed <<<<<<\n\nx==========x")
    except Exception as e:
            raise CustomException(e, sys)