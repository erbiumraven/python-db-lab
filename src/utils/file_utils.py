import os
import pandas as pd


def save_dataframe_to_assets(df: pd.DataFrame, filename: str, date_format: str = "%Y-%m-%d") -> str:
    project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
    assets_folder = os.path.join(project_root, "assets")
    os.makedirs(assets_folder, exist_ok=True)

    file_path = os.path.join(assets_folder, filename)
    df.to_csv(file_path, index=False, sep=",", encoding="utf-8", date_format=date_format)
    return file_path
