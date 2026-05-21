import pandas as pd

from transformation.adapters.mekong_transformer import MekongTransformer

class TransformerFactory:
    _transformers = {
        "MEKONG_SALINITY": MekongTransformer,
        # "CALCOFI":         CalCOFITransformer,
    }
    
    @staticmethod
    def create(name: str, path: str) -> pd.DataFrame:
        cls = TransformerFactory._transformers.get(name)
        if not cls:
            raise ValueError(f"No transformer registered for: '{name}'. Add it to TransformerFactory._transformers.")
        return cls(src_path=path).transform()