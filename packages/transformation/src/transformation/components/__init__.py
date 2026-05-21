import os, sys
from dotenv import load_dotenv
load_dotenv()
os.environ["KAGGLE_KEY"] = os.getenv("KAGGLE_API_TOKEN", "")

from core.logging import logger
from core.exception import CustomException

from transformation import TransformationConfig
from transformation.adapters.factory import TransformerFactory

class Transformation:
    def __init__(self, config: TransformationConfig):
        self.config   = config
        self.dfs = [
            (TransformerFactory.create(d["name"], d["path"]), d)
            for d in self.config.data_dirs
            if d["name"] in TransformerFactory._transformers
        ]
        logger.info(f"Loaded {len(self.dfs)} transformer(s): {[d['name'] for _, d in self.dfs]}")
    
    def _prepare_output_dirs(self):
        for d in [self.config.out_train_dir, self.config.out_valid_dir, self.config.out_infer_dir]:
            os.makedirs(d, exist_ok=True)
            
    def transform(self):
        try:
            self._prepare_output_dirs()
            schema = self.config.schema_config
            
            for df, d in self.dfs:
                name = d["name"].lower()
                n = len(df)
                train_end = int(n * schema.train_ratio)
                valid_end = int(n * (schema.train_ratio + schema.valid_ratio))
                
                df.iloc[:train_end].to_csv(self.config.out_train_dir / f"{name}.csv", index=False)
                df.iloc[train_end:valid_end].to_csv(self.config.out_valid_dir / f"{name}.csv", index=False)
                df.iloc[valid_end:].to_csv(self.config.out_infer_dir / f"{name}.csv", index=False)
                
                logger.info(f"{name}: train={train_end} | valid={valid_end-train_end} | infer={n-valid_end}")
        
        except Exception as e:
            raise CustomException(e, sys)
    
    def push_to_kaggle(self, message: str = "auto update") -> None:
        try:
            import kagglehub
            handle = f"{os.getenv('KAGGLE_USERNAME')}/{os.getenv('KAGGLE_DATASET_SLUG')}"
            kagglehub.dataset_upload(handle, self.config.root_dir, version_notes=message)
            
            logger.info(f"Pushed to Kaggle: {handle}")
        except Exception as e:
            raise CustomException(e, sys)