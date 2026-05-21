import json, numpy as np, pandas as pd

from dotenv import load_dotenv
load_dotenv()

import boto3
from scipy.stats import ks_2samp
from core.logging import logger
from core import load_csv_dir
from data_drift.config import DriftConfig

class DriftDetector:
    def __init__(self, config: DriftConfig):
        self.config = config
        self.s3     = boto3.client("s3")
    
    def run(self) -> dict:
        """Full pipeline: compute baseline → detect drift → upload to S3."""
        baseline = self._compute_baseline()
        self._save_baseline(baseline)
        self._upload_baseline()
        
        report = self._detect_drift(baseline)
        self._log_report(report)
        return report
    
    # ---------------- HELPERS ---------------------------------
    
    def _compute_baseline(self) -> dict:
        df = load_csv_dir(self.config.train_dir)
        baseline = {}
        
        for station, group in df.groupby("station_id"):
            values = group["salinity"].dropna().tolist()
            baseline[station] = {
                "mean":   float(np.mean(values)),
                "std":    float(np.std(values)),
                "p25":    float(np.percentile(values, 25)),
                "p75":    float(np.percentile(values, 75)),
                "p95":    float(np.percentile(values, 95)),
                "values": values,
            }
        
        logger.info(f"Baseline computed for {len(baseline)} stations")
        return baseline
    
    def _save_baseline(self, baseline: dict):
        # Don't save raw values to JSON — too large
        saveable = {
            station: {k: v for k, v in stats.items() if k != "values"}
            for station, stats in baseline.items()
        }
        
        self.config.baseline_path.write_text(json.dumps(saveable, indent=2))
        logger.info(f"Baseline saved → {self.config.baseline_path}")
        
    def _upload_baseline(self):
        self.s3.upload_file(
            Filename = str(self.config.baseline_path),
            Bucket   = self.config.aws_config.s3_bucket,
            Key      = self.config.aws_config.s3_key,
        )
        logger.info(
            f"Baseline uploaded → "
            f"s3://{self.config.aws_config.s3_bucket}/{self.config.aws_config.s3_key}"
        )
    
    # ---------------- HELPERS ---------------------------------
    
    def _detect_drift(self, baseline: dict) -> dict:
        """KS test: compare infer distribution vs baseline per station."""
        df = load_csv_dir(self.config.infer_dir)
        report = {"drifted": [], "stable": [], "missing": []}
        
        for station, stats in baseline.items():
            new_data = df[df["station_id"] == station]["salinity"].dropna().tolist()
            
            if len(new_data) < 2:
                report["missing"].append(station)
                continue
            
            if len(new_data) < 5:
                # Fallback: simple mean comparison
                mean_diff = abs(np.mean(new_data) - stats["mean"])
                drifted = mean_diff > 2 * stats["std"]
                entry = {
                    "station":   station,
                    "p_value":   None,
                    "ks_stat":   None,
                    "mean_diff": round(mean_diff, 4),
                    "method":    "mean_comparison",
                    "drifted":   drifted,
                }
            else:
                stat, p_value = ks_2samp(stats["values"], new_data)
                entry = {
                    "station": station,
                    "p_value": round(p_value, 4),
                    "ks_stat": round(float(stat), 4),
                    "method":  "ks_test",
                    "drifted": p_value < self.config.p_value_threshold,
                }
            
            if entry["drifted"]:
                report["drifted"].append(entry)
            else:
                report["stable"].append(entry)
        
        return report

    def _log_report(self, report: dict):
        logger.info(
            f"Drift report — drifted: "
            f"{len(report['drifted'])} | stable: {len(report['stable'])} | missing: {len(report['missing'])}"
        )
        for entry in report["drifted"]:
            logger.warning(f"  DRIFT: {entry['station']} | p={entry['p_value']} | ks={entry['ks_stat']}")