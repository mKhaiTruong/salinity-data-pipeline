from dataclasses import dataclass
from pathlib import Path

@dataclass(frozen=True)
class SchemaConfig:
    timestamp_col: str      # "timestamp"
    station_col:   str      # "station_id"
    salinity_col:  str      # "salinity"
    train_ratio:   float    # 0.7
    valid_ratio:   float    # 0.15
    
@dataclass(frozen=True)
class TransformationConfig:
    root_dir:       Path
    data_dirs:      tuple
    out_train_dir:  Path
    out_valid_dir:  Path
    out_infer_dir:  Path
    schema_config:  SchemaConfig