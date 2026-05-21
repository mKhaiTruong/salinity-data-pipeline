import os
from pathlib import Path

from core.constants import *
from core import read_yaml, create_directories
from data_drift import AWSConfig, DriftConfig

class ConfigurationManager:
    def __init__(self, 
                 config_filepath = CONFIG_FILE_PATH,
                 params_filepath = PARAMS_FILE_PATH):
        self.config = read_yaml(config_filepath)
        self.params = read_yaml(params_filepath)

        create_directories([self.config.artifacts_root])

    def get_drift_config(self) -> DriftConfig:
        config = self.config.drift_config
        params = self.params.drift_params
        create_directories([config.root_dir])
        
        transformation_root = Path(self.config.transformation_config.root_dir)
        
        return DriftConfig(
            root_dir            = Path(config.root_dir),
            train_dir           = transformation_root / "train",
            infer_dir           = transformation_root / "infer",
            baseline_path       = Path(config.root_dir) / "baseline.json",
            p_value_threshold   = params.p_value_threshold,
            aws_config          = AWSConfig(
                s3_bucket   = os.getenv("S3_BUCKET", "salinity-data-pipeline"),
                s3_key      = params.s3_key,
            )
        )