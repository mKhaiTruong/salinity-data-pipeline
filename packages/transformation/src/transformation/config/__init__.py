import os
from pathlib import Path
from itertools import chain
from dotenv import load_dotenv
load_dotenv()

from core.constants import *
from core import read_yaml, create_directories
from transformation import SchemaConfig, TransformationConfig

class ConfigurationManager:
    def __init__(self, 
                 config_filepath = CONFIG_FILE_PATH,
                 params_filepath = PARAMS_FILE_PATH):
        self.config = read_yaml(config_filepath)
        self.params = read_yaml(params_filepath)

        create_directories([self.config.artifacts_root])
    
    def _parse_sources(self, env_key: str) -> list:
        raw = os.getenv(env_key, "")
        if not raw.strip():
            return []
        
        sources = []
        for entry in raw.split(","):
            parts = entry.strip().split(":")
            
            if len(parts) != 3:
                continue
            
            name, src_type, source = parts
            sources.append({
                "name": name, 
                "src_type": src_type, 
                "source": source
            })
        
        return sources

    def get_transformation_config(self) -> TransformationConfig:
        config = self.config.transformation_config
        params = self.params.transformation_params
        create_directories([config.root_dir])
        
        # ----- DEFINING ALL SOURCES <<<<<<<<<<<<
        local_src  = self._parse_sources("LOCAL_SOURCES")
        kaggle_src = self._parse_sources("KAGGLE_SOURCES")
        ee_src     = self._parse_sources("EE_SOURCES")
        
        data_dirs = [
            {
                "path": Path(self.config.ingestion_config.root_dir) / s["name"],
                "name": s["name"]
            }
            for s in chain(local_src, kaggle_src, ee_src)
        ]
        
        transformation_config   = TransformationConfig(
            root_dir            = Path(config.root_dir),
            data_dirs           = data_dirs,
            out_train_dir       = Path(config.root_dir) / "train",
            out_valid_dir       = Path(config.root_dir) / "valid",
            out_infer_dir       = Path(config.root_dir) / "infer",
            schema_config       = SchemaConfig(
                timestamp_col   = params.timestamp_col,
                station_col     = params.station_col, 
                salinity_col    = params.salinity_col,
                train_ratio     = params.train_ratio,
                valid_ratio     = params.valid_ratio,
            )
        )
        
        return transformation_config