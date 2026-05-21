import sys

from core.logging import logger
from core.exception import CustomException
from data_drift.config import ConfigurationManager
from data_drift.components import DriftDetector

class DataDriftPipeline:
    def __init__(self):
        pass
        
    def main(self):
        cfg_manager = ConfigurationManager()
        drift_cfg   = cfg_manager.get_drift_config()
        detector    = DriftDetector(config=drift_cfg)
        report      = detector.run()
        return report


if __name__ == "__main__":
    STAGE_NAME = "Data Drift Stage"
    try:
        logger.info(f">>>>>> stage {STAGE_NAME} started <<<<<<")
        data_drift = DataDriftPipeline()
        data_drift.main()
        logger.info(f">>>>>> stage {STAGE_NAME} completed <<<<<<\n\nx==========x")
    except Exception as e:
            raise CustomException(e, sys)