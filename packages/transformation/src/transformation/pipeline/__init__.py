import sys

from core.logging import logger
from core.exception import CustomException
from transformation.config import ConfigurationManager
from transformation.components import Transformation

class TransformationPipeline:
    def __init__(self):
        pass
        
    def main(self):
        cfg_manager = ConfigurationManager()
        trans_cfg   = cfg_manager.get_transformation_config()
        transform   = Transformation(config=trans_cfg)
        transform.transform()
        transform.push_to_kaggle()


if __name__ == "__main__":
    STAGE_NAME = "Data Transformation Stage"
    try:
        logger.info(f">>>>>> stage {STAGE_NAME} started <<<<<<")
        transform = TransformationPipeline()
        transform.main()
        logger.info(f">>>>>> stage {STAGE_NAME} completed <<<<<<\n\nx==========x")
    except Exception as e:
            raise CustomException(e, sys)