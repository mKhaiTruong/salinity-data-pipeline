from dataclasses import dataclass
from pathlib import Path

@dataclass(frozen=True)
class AWSConfig: 
    s3_bucket:      str
    s3_key:         str         # "baseline/salinity_baseline.json"

@dataclass(frozen=True)
class DriftConfig:
    root_dir:           Path
    train_dir:          Path        # source baseline
    infer_dir:          Path        # source new data  
    baseline_path:      Path        
    p_value_threshold:  float    # 0.05
    aws_config:         AWSConfig