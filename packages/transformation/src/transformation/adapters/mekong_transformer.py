from pathlib import Path
import pandas as pd

from core.logging import logger
from transformation.adapters import BaseTransformer

class MekongTransformer(BaseTransformer):
    
    ID_COLS = ["Station", "River", "Province", 
               "The distance between river and station (km)", "Year"]
    
    def __init__(self, src_path: str):
        self.src_path = src_path
    
    def transform(self) -> pd.DataFrame:
        path = Path(self.src_path)
        csv_files = list(path.glob("*.csv"))
        if not csv_files:
            raise FileNotFoundError(f"No CSV found in {self.src_path}")
        
        dfs = []
        for f in csv_files:
            df = pd.read_csv(f)
            df = self._validate(df)
            dfs.append(self._process(df))
        
        result = pd.concat(dfs, ignore_index=True)
        result = result.sort_values("timestamp").reset_index(drop=True)
        logger.info(f"Mekong transform: {len(result)} rows, {result['station_id'].nunique()} stations")
        return result
    
    def _validate(self, df: pd.DataFrame) -> pd.DataFrame:
        required = set(self.ID_COLS)
        missing_cols = required - set(df.columns)
        if missing_cols:
            raise ValueError(f"Missing columns: {missing_cols}")
        
        df = df.dropna(subset=["Year", "Station"])
        
        df["Year"] = pd.to_numeric(df["Year"], errors="coerce")
        df = df.dropna(subset=["Year"])
        df["Year"] = df["Year"].astype(int)
        
        date_cols = [c for c in df.columns if c not in self.ID_COLS]
        for col in date_cols:
            df[col] = pd.to_numeric(df[col], errors="coerce")
        
        return df
    
    def _process(self, df: pd.DataFrame) -> pd.DataFrame:
        date_cols = [c for c in df.columns if c not in self.ID_COLS]
        
        melted = df.melt(
            id_vars    = self.ID_COLS,
            value_vars = date_cols,
            var_name   = "period",
            value_name = "salinity"
        )
        
        melted["timestamp"] = melted.apply(
            lambda r: self._parse_period(r["period"], int(r["Year"])), axis=1
        )
        
        result = melted.rename(columns={
            "Station":  "station_id",
            "River":    "river",
            "Province": "province",
            "The distance between river and station (km)": "distance_km",
        })[[
            "timestamp", "station_id", "river", 
            "province", "distance_km", "salinity"
        ]]
        
        result["distance_km"] = pd.to_numeric(result["distance_km"], errors="coerce")
        result = result.dropna(subset=["salinity"])
        return result

    def _parse_period(self, period: str, year: int) -> pd.Timestamp:
        # "01/01 - 10/01" → midpoint → 5/01
        try:
            start_str = period.split("-")[0].strip()   # "01/01"
            day, month = start_str.split("/")
            start = pd.Timestamp(year=year, month=int(month), day=int(day))
            return start + pd.Timedelta(days=5)
        except Exception:
            return pd.NaT