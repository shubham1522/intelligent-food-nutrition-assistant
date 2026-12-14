from pathlib import Path
from pydantic_settings import BaseSettings, SettingsConfigDict

ROOT_DIR = Path(__file__).resolve().parents[1]
class Settings(BaseSettings):
    app_name: str = "Intelligent Food Recognition & Nutrition Assistant"
    mongodb_uri: str = "mongodb://localhost:27017"
    mongodb_database: str = "food_nutrition_assistant"
    jwt_secret: str = "development-only-change-this-secret"
    jwt_algorithm: str = "HS256"
    access_token_minutes: int = 1440
    model_path: str = "models/food_classifier.pth"
    class_names_path: str = "models/class_names.json"
    yolo_model_path: str = "models/food_detector.pt"
    nutrition_csv: str = "data/nutrition/food_nutrition.csv"
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")
settings = Settings()
def project_path(value: str) -> Path:
    p=Path(value)
    return p if p.is_absolute() else ROOT_DIR/p
